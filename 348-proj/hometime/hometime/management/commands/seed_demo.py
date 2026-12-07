"""Fills the demo database with made-up people, friends and events. Log in as demo / homietime."""
import hashlib
from datetime import date, timedelta

from django.core.management.base import BaseCommand

from hometime.models import Event, Friend, User

PEOPLE = [
    # username, first, last, bio
    ("demo", "Alex", "Rivera", "CS junior. Free most evenings, always down for intramurals."),
    ("maya", "Maya", "Chen", "Coffee, climbing and too many group projects."),
    ("jordan", "Jordan", "Ellis", "Pickup basketball at the Co-Rec, Tuesdays and Thursdays."),
    ("priya", "Priya", "Patel", "Chem major. Library 3rd floor is my second home."),
    ("sam", "Sam", "Okafor", "Intramural soccer captain. Ask me about Friday games."),
]

# username, day offset, name, type, start, end, notes
EVENTS = [
    ("demo", 0, "CS 348", "Class", "10:30", "11:20", "Bring laptop for the SQL demo"),
    ("demo", 0, "Gym", "Workout", "17:00", "18:00", "Leg day"),
    ("demo", 1, "Standup", "Meeting", "14:00", "14:30", "Demo the find-a-time page"),
    ("demo", 2, "Soccer", "Sports", "19:00", "20:00", "Field 3"),
    ("demo", 3, "Study", "Study", "16:00", "18:00", "Midterm review, room 2142"),
    ("maya", 0, "Climbing", "Workout", "18:00", "19:30", "Bouldering wall"),
    ("maya", 1, "Chem lab", "Class", "13:30", "16:20", "Lab report due Friday"),
    ("jordan", 0, "Pickup basketball", "Sports", "19:00", "20:30", "Co-Rec court 2"),
    ("priya", 0, "Library", "Study", "12:00", "15:00", "3rd floor"),
    ("sam", 2, "Intramural soccer", "Sports", "19:00", "20:00", "Field 3"),
]


def sha1(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()


class Command(BaseCommand):
    help = "Reset the demo database to made-up sample data."

    def handle(self, *args, **opts):
        Event.objects.all().delete()
        Friend.objects.all().delete()
        User.objects.all().delete()
        users = {}
        for username, first, last, bio in PEOPLE:
            users[username] = User.objects.create(
                username=username, firstname=first, lastname=last, bio=bio,
                email=f"{username}@example.com", passwordHash=sha1("homietime"),
            )
        for name in ("maya", "jordan", "priya", "sam"):
            Friend.objects.create(friendedBy="demo", friendUserName=name, friend=users["demo"])
        today = date.today()
        for username, offset, name, kind, start, end, notes in EVENTS:
            Event.objects.create(
                user=users[username], name=name, type=kind, day=(today + timedelta(days=offset)).isoformat(),
                start_time=start, end_time=end, notes=notes,
            )
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(PEOPLE)} people and {len(EVENTS)} events. Log in as demo / homietime."))
