from datetime import datetime

from django import template

register = template.Library()

AVATAR_COLORS = ["#7FB8CC", "#3DCB8C", "#F2B84B", "#FF8A5B", "#B58CFF", "#F27BB0", "#6FA8FF", "#A8D672"]
TYPE_KEYWORDS = {
    "class": ["class", "lecture", "lab", "recitation"],
    "workout": ["workout", "gym", "run", "climb", "lift"],
    "study": ["study", "homework", "library", "exam"],
    "sports": ["sport", "game", "soccer", "basketball", "intramural"],
    "meeting": ["meeting", "standup", "work", "club"],
    "social": ["social", "party", "dinner", "hang", "movie"],
}


@register.filter
def initials(user):
    letters = (user.firstname or "")[:1] + (user.lastname or "")[:1]
    return (letters or (user.username or "?")[:2]).upper()


@register.filter
def avatar_color(user):
    # Fibonacci hashing spreads similar usernames across the palette.
    h = 0
    for ch in user.username or "":
        h = (h * 31 + ord(ch)) & 0xFFFFFFFF
    return AVATAR_COLORS[((h * 2654435769) & 0xFFFFFFFF) >> 29]


@register.filter
def time12(value):
    try:
        return datetime.strptime(str(value)[:5], "%H:%M").strftime("%-I:%M %p")
    except ValueError:
        return value


@register.filter
def type_slug(value):
    text = (value or "").lower()
    for slug, words in TYPE_KEYWORDS.items():
        if any(w in text for w in words):
            return slug
    return "other"
