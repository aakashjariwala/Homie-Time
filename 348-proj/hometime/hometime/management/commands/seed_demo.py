"""Fills the demo database with made-up people, friends and events. Log in as demo / homietime."""
from datetime import date, timedelta

from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand

from hometime.models import Event, Friend, User

PEOPLE = [
    # username, first, last, bio
    ("demo", "Alex", "Rivera", "CS junior. Free most evenings, always down for intramurals."),
    ("maya", "Maya", "Chen", "Coffee, climbing and too many group projects."),
    ("jordan", "Jordan", "Ellis", "Pickup basketball at the Co-Rec, Tuesdays and Thursdays."),
    ("priya", "Priya", "Patel", "Chem major. Library 3rd floor is my second home."),
    ("sam", "Sam", "Okafor", "Intramural soccer captain. Ask me about Friday games."),
    ("leo", "Leo", "Park", "New on the third floor. Always up for board games."),  # not a homie yet, so you can add someone
]

# username, day offset, name, type, start, end, notes
EVENTS = [
    ("demo", 0, "CS 348", "Class", "10:30", "11:20", "Bring laptop for the SQL demo"),
    ("demo", 0, "Lunch with Priya", "Social", "12:00", "13:00", "Union food court"),
    ("demo", 0, "Gym", "Workout", "17:00", "18:00", "Leg day"),
    ("demo", 0, "Problem set 6", "Study", "20:00", "21:30", "Due Friday"),
    ("demo", 1, "Standup", "Meeting", "14:00", "14:30", "Demo the find-a-time page"),
    ("demo", 1, "CS 348", "Class", "10:30", "11:20", ""),
    ("demo", 2, "Soccer", "Sports", "19:00", "20:00", "Field 3"),
    ("demo", 3, "Study group", "Study", "16:00", "18:00", "Midterm review, room 2142"),
    ("demo", 4, "Movie night", "Social", "20:00", "22:30", "Maya is picking"),
    ("demo", 8, "CS 348 midterm", "Class", "18:30", "20:00", "Bring a pencil and ID"),
    ("demo", -2, "Climbing", "Workout", "18:00", "19:30", ""),
    ("maya", 0, "Chem lecture", "Class", "09:30", "10:20", ""),
    ("maya", 0, "Chem lab", "Class", "13:30", "16:20", "Lab report due Friday"),
    ("maya", 0, "Climbing", "Workout", "18:00", "19:30", "Bouldering wall"),
    ("maya", 1, "Office hours", "Meeting", "15:00", "16:00", ""),
    ("jordan", 0, "Pickup basketball", "Sports", "19:00", "20:30", "Co-Rec court 2"),
    ("priya", 0, "Lunch with Alex", "Social", "12:00", "13:00", "Union food court"),
    ("priya", 0, "Library", "Study", "14:00", "17:00", "3rd floor"),
    ("sam", 2, "Intramural soccer", "Sports", "19:00", "20:00", "Field 3"),
]


class Command(BaseCommand):
    help = "Reset the demo database to made-up sample data."

    def handle(self, *args, **opts):
        Event.objects.all().delete()
        Friend.objects.all().delete()
        User.objects.all().delete()
        users = {}
        password = make_password("homietime")
        for username, first, last, bio in PEOPLE:
            users[username] = User.objects.create(
                username=username, firstname=first, lastname=last, bio=bio,
                email=f"{username}@example.com", passwordHash=password,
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
