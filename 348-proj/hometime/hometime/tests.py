import hashlib
from datetime import date, timedelta

from django.contrib.auth.hashers import make_password
from django.test import TestCase
from django.urls import reverse

from .models import Event, Friend, User


def make_user(username, first="Test", password="secret123"):
    return User.objects.create(username=username, firstname=first, lastname="User", email=f"{username}@example.com",
                               bio="", passwordHash=make_password(password))


class HomieTimeTests(TestCase):
    def setUp(self):
        self.alex = make_user("alex", "Alex")
        self.maya = make_user("maya", "Maya")
        self.today = date.today().isoformat()

    def login(self, username="alex", password="secret123"):
        return self.client.post(reverse("login"), {"username": username, "password": password})

    def event(self, user, name="Gym", day=None, start="17:00", end="18:00"):
        return Event.objects.create(user=user, name=name, type="Workout", day=day or self.today,
                                    start_time=start, end_time=end, notes="")

    # sign-in
    def test_pages_redirect_to_login_when_signed_out(self):
        for name in ["home", "view", "homielist", "findtime", "profile", "createEvent"]:
            self.assertRedirects(self.client.get(reverse(name)), reverse("login"))

    def test_bad_login_shows_an_inline_error(self):
        response = self.login(password="nope")
        self.assertContains(response, "don&#x27;t match an account")

    def test_login_and_logout(self):
        self.assertRedirects(self.login(), reverse("home"))
        self.assertContains(self.client.get(reverse("home")), "Hey Alex")
        self.client.post(reverse("logout"))
        self.assertRedirects(self.client.get(reverse("home")), reverse("login"))

    def test_old_sha1_passwords_still_work_and_get_upgraded(self):
        old = User.objects.create(username="old", firstname="Old", passwordHash=hashlib.sha1(b"legacy1").hexdigest())
        self.assertRedirects(self.login("old", "legacy1"), reverse("home"))
        old.refresh_from_db()
        self.assertTrue(old.passwordHash.startswith("pbkdf2_sha256$"))

    def test_sign_up_validates_and_signs_you_in(self):
        bad = self.client.post(reverse("createAccount"), {"firstname": "", "username": "alex", "password": "abc", "password-re": "abc"})
        self.assertContains(bad, "Add your first name.")
        self.assertContains(bad, "That username is taken.")
        self.assertContains(bad, "Use at least 6 characters.")
        mismatch = self.client.post(reverse("createAccount"), {"firstname": "Sam", "username": "sam", "password": "abcdef", "password-re": "abcdeg"})
        self.assertContains(mismatch, "The passwords don&#x27;t match.")
        good = self.client.post(reverse("createAccount"), {"firstname": "Sam", "username": "sam", "password": "abcdef", "password-re": "abcdef"})
        self.assertRedirects(good, reverse("home"))
        self.assertNotEqual(User.objects.get(username="sam").passwordHash, "abcdef")

    # calendar and events
    def test_calendar_shows_the_picked_day_not_a_placeholder(self):
        self.login()
        self.event(self.alex, "Gym")
        self.event(self.alex, "Later thing", day=(date.today() + timedelta(days=3)).isoformat())
        response = self.client.get(reverse("view"), {"day": self.today})
        self.assertNotContains(response, "MM/DD/YYYY")
        self.assertContains(response, date.today().strftime("%B"))
        self.assertContains(response, "Gym")
        self.assertNotContains(response, "Later thing")
        self.assertContains(self.client.get(reverse("view")), "Later thing")

    def test_create_event_validates_times(self):
        self.login()
        response = self.client.post(reverse("createEvent"), {"name": "Gym", "type": "Workout", "day": self.today, "start_time": "18:00", "end_time": "17:00"})
        self.assertContains(response, "It has to end after it starts.")
        self.assertFalse(Event.objects.exists())
        response = self.client.post(reverse("createEvent"), {"name": "Gym", "type": "Workout", "day": self.today, "start_time": "17:00", "end_time": "18:00"})
        self.assertRedirects(response, f"{reverse('view')}?day={self.today}")
        self.assertEqual(self.alex.myEvents.count(), 1)

    def test_two_people_can_have_the_same_event(self):
        self.event(self.maya, "Gym")
        self.login()
        self.client.post(reverse("createEvent"), {"name": "Gym", "type": "Workout", "day": self.today, "start_time": "17:00", "end_time": "18:00"})
        self.assertEqual(self.alex.myEvents.count(), 1)

    def test_edit_and_delete_own_event(self):
        self.login()
        event = self.event(self.alex)
        self.client.post(reverse("editEvent", args=[event.event_id]), {"name": "Leg day", "type": "Workout", "day": self.today, "start_time": "17:00", "end_time": "18:30"})
        event.refresh_from_db()
        self.assertEqual((event.name, event.end_time), ("Leg day", "18:30"))
        self.assertEqual(self.client.get(reverse("deleteEvent", args=[event.event_id])).status_code, 405)
        response = self.client.post(reverse("deleteEvent", args=[event.event_id]), {"next": "/view/"})
        self.assertRedirects(response, "/view/")
        self.assertFalse(Event.objects.exists())

    def test_cannot_touch_someone_elses_event(self):
        self.login()
        theirs = self.event(self.maya)
        self.assertEqual(self.client.get(reverse("editEvent", args=[theirs.event_id])).status_code, 404)
        self.assertEqual(self.client.post(reverse("deleteEvent", args=[theirs.event_id])).status_code, 404)
        self.assertTrue(Event.objects.filter(pk=theirs.pk).exists())

    # homies
    def test_add_and_remove_homies(self):
        self.login()
        page = self.client.post(reverse("homielist"), {"friend": "alex"}, follow=True)
        self.assertContains(page, "You can&#x27;t add yourself.")
        page = self.client.post(reverse("homielist"), {"friend": "ghost"}, follow=True)
        self.assertContains(page, "No one goes by @ghost.")
        page = self.client.post(reverse("homielist"), {"friend": "maya"}, follow=True)
        self.assertContains(page, "Added Maya.")
        page = self.client.post(reverse("homielist"), {"friend": "maya"}, follow=True)
        self.assertContains(page, "already one of your homies")
        self.assertEqual(Friend.objects.filter(friend=self.alex).count(), 1)
        self.assertContains(self.client.get(reverse("viewHomie", args=["maya"])), "Find time with Maya")
        self.client.post(reverse("homielist"), {"deleteHomie": "maya"})
        self.assertFalse(Friend.objects.exists())
        self.assertEqual(self.client.get(reverse("viewHomie", args=["maya"])).status_code, 404)

    # find homie time
    def test_find_time_lines_up_both_days(self):
        Friend.objects.create(friendedBy="alex", friendUserName="maya", friend=self.alex)
        self.event(self.alex, "Gym")
        self.event(self.maya, "Chem lab", start="13:30", end="16:20")
        self.event(self.maya, "Tomorrow thing", day=(date.today() + timedelta(days=1)).isoformat())
        self.login()
        response = self.client.get(reverse("findtime"), {"friend": "maya", "day": self.today})
        self.assertContains(response, "Gym")
        self.assertContains(response, "Chem lab")
        self.assertNotContains(response, "Tomorrow thing")
        self.assertContains(self.client.get(reverse("findtime"), {"friend": "stranger"}), "Pick one of your homies.")

    # profile
    def test_profile_saves_with_post(self):
        self.login()
        self.client.get(reverse("profile"), {"name": "Hacked"})
        self.alex.refresh_from_db()
        self.assertEqual(self.alex.firstname, "Alex")
        self.client.post(reverse("profile"), {"firstname": "Alexis", "lastname": "R", "email": "a@example.com", "bio": "Hi"})
        self.alex.refresh_from_db()
        self.assertEqual((self.alex.firstname, self.alex.bio), ("Alexis", "Hi"))
        self.assertContains(self.client.post(reverse("profile"), {"firstname": ""}), "can&#x27;t be empty")
