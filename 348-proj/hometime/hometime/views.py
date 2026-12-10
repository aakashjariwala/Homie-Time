import calendar
import hashlib
import uuid
from datetime import date, datetime, timedelta
from functools import wraps

from django.contrib import messages
from django.contrib.auth.hashers import check_password, make_password
from django.db import transaction
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Event, Friend, User

EVENT_TYPES = ["Class", "Workout", "Study", "Sports", "Meeting", "Social"]
MAX_PHOTO_BYTES = 5 * 1024 * 1024


# ---------- helpers ----------

def parse_day(value):
    try:
        return date.fromisoformat(str(value))
    except (TypeError, ValueError):
        return None


def minutes(value):
    """'17:30' -> 1050. None if it isn't a time."""
    try:
        hours, mins = str(value).split(":")[:2]
        hours, mins = int(hours), int(mins)
    except (ValueError, AttributeError):
        return None
    if not (0 <= hours < 24 and 0 <= mins < 60):
        return None
    return hours * 60 + mins


def by_start(event):
    found = minutes(event.start_time)
    return found if found is not None else 24 * 60


def password_matches(user, raw):
    stored = user.passwordHash or ""
    if "$" in stored:
        return check_password(raw, stored)
    # Accounts made before the 2026 remaster store an unsalted SHA-1 digest.
    # Accept it once, then replace it with a proper salted hash.
    if stored and stored == hashlib.sha1(raw.encode("utf-8")).hexdigest():
        user.passwordHash = make_password(raw)
        user.save(update_fields=["passwordHash"])
        return True
    return False


def current_user(request):
    username = request.session.get("username")
    if not username:
        return None
    return User.objects.filter(username=username).first()


def signed_in(view):
    """Send people who aren't signed in back to the login page instead of crashing."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        user = current_user(request)
        if user is None:
            request.session.flush()
            return redirect("login")
        request.homie = user
        return view(request, *args, **kwargs)
    return wrapper


def page(request, template, nav, context=None):
    context = dict(context or {})
    context["me"] = request.homie
    context["nav"] = nav
    return render(request, template, context)


def friends_of(user):
    names = Friend.objects.filter(friend=user).values_list("friendUserName", flat=True)
    return list(User.objects.filter(username__in=list(names)).order_by("firstname", "lastname", "username"))


def is_friend(user, username):
    return Friend.objects.filter(friend=user, friendUserName=username).exists()


def group_by_day(events, newest_first=False):
    groups = {}
    for event in events:
        groups.setdefault(parse_day(event.day), []).append(event)
    dated = sorted((d for d in groups if d is not None), reverse=newest_first)
    result = [(d, sorted(groups[d], key=by_start)) for d in dated]
    if None in groups:
        result.append((None, groups[None]))
    return result


def own_event(request, event_id):
    try:
        key = uuid.UUID(str(event_id))
    except ValueError:
        raise Http404("No such event")
    event = Event.objects.filter(event_id=key, user=request.homie).first()
    if event is None:
        raise Http404("No such event")
    return event


# ---------- accounts ----------

def login(request):
    if current_user(request):
        return redirect("home")
    error = None
    username = ""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = User.objects.filter(username=username).first() if username else None
        if user and password_matches(user, password):
            request.session.cycle_key()
            request.session["username"] = user.username
            return redirect("home")
        error = "That username and password don't match an account."
    return render(request, "login.html", {"error": error, "username": username})


@require_POST
def logout(request):
    request.session.flush()
    return redirect("login")


@transaction.atomic
def createAccount(request):
    if current_user(request):
        return redirect("home")
    fields = ["firstname", "lastname", "username", "email", "bio"]
    values = {f: "" for f in fields}
    errors = {}
    if request.method == "POST":
        values = {f: request.POST.get(f, "").strip() for f in fields}
        password = request.POST.get("password", "")
        again = request.POST.get("password-re", "")
        username = values["username"]
        if not values["firstname"]:
            errors["firstname"] = "Add your first name."
        if not username:
            errors["username"] = "Pick a username."
        elif " " in username or len(username) > 50:
            errors["username"] = "Use up to 50 characters, no spaces."
        elif User.objects.filter(username=username).exists():
            errors["username"] = "That username is taken."
        if values["email"] and "@" not in values["email"]:
            errors["email"] = "That doesn't look like an email address."
        if len(values["bio"]) > 300:
            errors["bio"] = "Keep it under 300 characters."
        if len(password) < 6:
            errors["password"] = "Use at least 6 characters."
        elif password != again:
            errors["password_re"] = "The passwords don't match."
        if not errors:
            User.objects.create(
                firstname=values["firstname"][:50], lastname=values["lastname"][:50],
                username=username, email=values["email"][:50], bio=values["bio"],
                passwordHash=make_password(password),
            )
            request.session.cycle_key()
            request.session["username"] = username
            messages.success(request, f"Welcome to Homie Time, {values['firstname']}!")
            return redirect("home")
    return render(request, "createAccount.html", {"values": values, "errors": errors})


@signed_in
def profile(request):
    user = request.homie
    errors = {}
    if request.method == "POST":
        firstname = request.POST.get("firstname", "").strip()
        lastname = request.POST.get("lastname", "").strip()
        email = request.POST.get("email", "").strip()
        bio = request.POST.get("bio", "").strip()
        photo = request.FILES.get("profile_pic")
        if not firstname:
            errors["firstname"] = "Your first name can't be empty."
        if email and "@" not in email:
            errors["email"] = "That doesn't look like an email address."
        if len(bio) > 300:
            errors["bio"] = "Keep it under 300 characters."
        if photo and (not (photo.content_type or "").startswith("image/") or photo.size > MAX_PHOTO_BYTES):
            errors["profile_pic"] = "Pick an image under 5 MB."
        if not errors:
            user.firstname, user.lastname, user.email, user.bio = firstname[:50], lastname[:50], email[:50], bio
            if photo:
                user.profile_pic = photo
            user.save()
            messages.success(request, "Profile saved.")
            return redirect("profile")
        user.firstname, user.lastname, user.email, user.bio = firstname, lastname, email, bio
    return page(request, "profile.html", "profile", {
        "errors": errors,
        "event_count": user.myEvents.count(),
        "friend_count": Friend.objects.filter(friend=user).count(),
    })


def editprofileimage(request):
    # The photo upload now lives on the profile page.
    return redirect("profile")


# ---------- home and calendar ----------

@signed_in
def home(request):
    user = request.homie
    today = date.today()
    events = list(user.myEvents.all())
    todays = sorted((e for e in events if parse_day(e.day) == today), key=by_start)
    soon = [e for e in events if (d := parse_day(e.day)) and today < d <= today + timedelta(days=6)]
    return page(request, "home.html", "home", {
        "today": today,
        "todays": todays,
        "week": group_by_day(soon),
        "friends": friends_of(user),
    })


@signed_in
def viewcal(request):
    user = request.homie
    today = date.today()
    selected = parse_day(request.GET.get("day"))
    try:
        first = datetime.strptime(request.GET["month"], "%Y-%m").date()
    except (KeyError, ValueError):
        first = (selected or today).replace(day=1)

    events = list(user.myEvents.all())
    counts = {}
    for event in events:
        counts[parse_day(event.day)] = counts.get(parse_day(event.day), 0) + 1

    weeks = [
        [{
            "date": d,
            "out": d.month != first.month,
            "today": d == today,
            "selected": d == selected,
            "dots": range(min(counts.get(d, 0), 3)),
        } for d in week]
        for week in calendar.Calendar(firstweekday=6).monthdatescalendar(first.year, first.month)
    ]

    if selected:
        day_events = sorted((e for e in events if parse_day(e.day) == selected), key=by_start)
        sections = [{"title": None, "groups": [(selected, day_events)]}]
    else:
        upcoming = [e for e in events if (d := parse_day(e.day)) and d >= today]
        past = [e for e in events if (d := parse_day(e.day)) and d < today]
        undated = [e for e in events if parse_day(e.day) is None]
        sections = [
            {"title": "Upcoming", "groups": group_by_day(upcoming)},
            {"title": "Earlier", "groups": group_by_day(past, newest_first=True)},
        ]
        if undated:
            sections.append({"title": "No date", "groups": [(None, undated)]})
        sections = [s for s in sections if s["groups"]]

    return page(request, "viewcal.html", "calendar", {
        "today": today,
        "selected": selected,
        "month": first,
        "prev_month": (first - timedelta(days=1)).strftime("%Y-%m"),
        "next_month": (first + timedelta(days=32)).strftime("%Y-%m"),
        "weeks": weeks,
        "sections": sections,
    })


# ---------- events ----------

EVENT_FIELDS = ["name", "type", "day", "start_time", "end_time", "notes"]


def event_form(request, event=None):
    if event:
        values = {f: getattr(event, f) or "" for f in EVENT_FIELDS}
    else:
        day = parse_day(request.GET.get("day")) or date.today()
        values = {"name": "", "type": "", "day": day.isoformat(), "start_time": "", "end_time": "", "notes": ""}
    errors = {}
    if request.method == "POST":
        values = {f: request.POST.get(f, "").strip() for f in EVENT_FIELDS}
        start, end = minutes(values["start_time"]), minutes(values["end_time"])
        if not values["name"]:
            errors["name"] = "Give it a name."
        elif len(values["name"]) > 50:
            errors["name"] = "Keep it under 50 characters."
        if len(values["type"]) > 50:
            errors["type"] = "Keep it under 50 characters."
        if not parse_day(values["day"]):
            errors["day"] = "Pick a day."
        if start is None:
            errors["start_time"] = "Pick a start time."
        if end is None:
            errors["end_time"] = "Pick an end time."
        elif start is not None and end <= start:
            errors["end_time"] = "It has to end after it starts."
        if len(values["notes"]) > 300:
            errors["notes"] = "Keep notes under 300 characters."
        if not errors:
            clash = Event.objects.filter(user=request.homie, name=values["name"], day=values["day"], start_time=values["start_time"])
            if event:
                clash = clash.exclude(pk=event.pk)
            if clash.exists():
                errors["name"] = "You already have this event at that time."
        if not errors:
            with transaction.atomic():
                target = event or Event(user=request.homie)
                for field in EVENT_FIELDS:
                    setattr(target, field, values[field])
                target.save()
            messages.success(request, f"Saved {values['name']}.")
            return redirect(f"{reverse('view')}?day={values['day']}")
    return page(request, "eventForm.html", "calendar", {
        "event": event, "values": values, "errors": errors, "types": EVENT_TYPES,
    })


@signed_in
def createEvent(request):
    return event_form(request)


@signed_in
def editEvent(request, event_id):
    return event_form(request, own_event(request, event_id))


@require_POST
@signed_in
def deleteEvent(request, event_id):
    event = own_event(request, event_id)
    name = event.name
    with transaction.atomic():
        event.delete()
    messages.success(request, f"Deleted {name}.")
    target = request.POST.get("next", "")
    return redirect(target if target.startswith("/") and not target.startswith("//") else "view")


# ---------- homies ----------

@signed_in
def homielist(request):
    user = request.homie
    if request.method == "POST":
        if "friend" in request.POST:
            wanted = request.POST.get("friend", "").strip().lstrip("@")
            other = User.objects.filter(username=wanted).first() if wanted else None
            if not wanted:
                messages.error(request, "Type a username to add.")
            elif other is None:
                messages.error(request, f"No one goes by @{wanted}.")
            elif other.pk == user.pk:
                messages.error(request, "You can't add yourself.")
            elif is_friend(user, other.username):
                messages.error(request, f"{other.firstname or other.username} is already one of your homies.")
            else:
                Friend.objects.create(friendedBy=user.username, friendUserName=other.username, friend=user)
                messages.success(request, f"Added {other.firstname or other.username}.")
        elif "deleteHomie" in request.POST:
            chosen = request.POST["deleteHomie"]
            removed, _ = Friend.objects.filter(friend=user, friendUserName=chosen).delete()
            if removed:
                messages.success(request, f"Removed @{chosen} from your homies.")
        return redirect("homielist")
    return page(request, "homielist.html", "homies", {"friends": friends_of(user)})


@signed_in
def viewHomie(request, username):
    if not is_friend(request.homie, username):
        raise Http404("Not one of your homies")
    friend = User.objects.filter(username=username).first()
    if friend is None:
        raise Http404("No such user")
    return page(request, "viewHomie.html", "homies", {"friend": friend})


# ---------- find homie time ----------

HOUR_PX = 56


def timeline(events, lo):
    blocks = []
    for event in sorted(events, key=by_start):
        start, end = minutes(event.start_time), minutes(event.end_time)
        if start is None:
            continue
        if end is None or end <= start:
            end = start + 30
        height = max(round((end - start) / 60 * HOUR_PX) - 3, 24)
        blocks.append({
            "event": event,
            "top": round((start - lo) / 60 * HOUR_PX),
            "height": height,
            "short": height < 42,
        })
    return blocks


@signed_in
def findtime(request):
    user = request.homie
    friends = friends_of(user)
    day = parse_day(request.GET.get("day")) or date.today()
    chosen = request.GET.get("friend", "")
    friend = next((f for f in friends if f.username == chosen), None)
    context = {"friends": friends, "day": day, "friend": friend, "chosen": chosen}
    if chosen and friend is None:
        context["error"] = "Pick one of your homies."
    if friend:
        mine = [e for e in user.myEvents.all() if parse_day(e.day) == day]
        theirs = [e for e in friend.myEvents.all() if parse_day(e.day) == day]
        starts, ends = [], []
        for e in mine + theirs:
            start, end = minutes(e.start_time), minutes(e.end_time)
            if start is not None:
                starts.append(start)
                ends.append(end if end is not None and end > start else start + 30)
        lo = min([8 * 60] + [s // 60 * 60 for s in starts])
        hi = min(max([22 * 60] + [-(-e // 60) * 60 for e in ends]), 24 * 60)
        context.update({
            "mine": timeline(mine, lo),
            "theirs": timeline(theirs, lo),
            "hours": [{"label": datetime(2000, 1, 1, h % 24).strftime("%-I %p"), "top": (h * 60 - lo) // 60 * HOUR_PX}
                      for h in range(lo // 60, hi // 60 + 1)],
            "height": (hi - lo) // 60 * HOUR_PX,
            "free_day": not mine and not theirs,
        })
    return page(request, "findtime.html", "findtime", context)
