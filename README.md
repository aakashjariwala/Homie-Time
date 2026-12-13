<div align="center">

<img src="348-proj/hometime/theme/static/icons/logo.png" alt="Homie Time logo" width="200">

# Homie Time

**A web app for finding time to hang out. Put your classes and plans on a calendar, add your friends, then see your day next to theirs and spot when you're both free. Four of us built it for CS 348 (databases) in fall 2022, and I fixed it up in 2026.**

[Demo](#demo) · [Run it](#run-it) · [How it works](#how-it-works) · [Limits](#limits) · [Team](#team)

[![CI](https://github.com/aakashjariwala/Homie-Time/actions/workflows/ci.yml/badge.svg)](https://github.com/aakashjariwala/Homie-Time/actions/workflows/ci.yml)
![Django 4](https://img.shields.io/badge/Django_4-092E20?logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)

<img src="docs/readme/hero.png" alt="The calendar page: upcoming events grouped by day, each with a colored type tag, next to a month calendar with dots on the days that have events" width="100%">

</div>

## Why

Finding an hour when you and a friend are both free usually takes a string of texts. If both your schedules are already in one place, you can just look.

## Demo

<picture>
  <source type="image/avif" srcset="docs/readme/demo.avif">
  <img src="docs/readme/demo.webp" alt="Gym joins a list of three events for the day. Priya is picked from four friends. Both days line up side by side, with a gap from 6 to 8 PM, and Dinner with Priya goes into it" width="100%">
</picture>

<sub>Everything here is the app's own screens with its demo data: made-up people and events.</sub>

## What it does

**See when you're both free.** Pick a friend and a day, and both schedules line up on one timeline.

<img src="docs/readme/feature-gap.png" alt="Two schedules side by side from 2 PM: Gym and Problem set 6 on the left, Library on the right. Labels: 'Priya's day' and 'Both free, 6 to 8'" width="100%">

**Keep your week in one place.** Dots show which days have something on, up to three per day.

<img src="docs/readme/feature-month.png" alt="The month calendar for December 2026 with the 13th picked. Labels: 'Pick a day, see only that day' and 'A color for each type'" width="100%">

**Add a friend in one step.** Their events are ready to compare right away.

<img src="docs/readme/feature-homies.png" alt="The Add a homie form with the username leo typed in. Label: 'All you need is a username'" width="100%">

**And the rest:**
- Events have a type, a day, a start and end time, and notes. You can edit or delete your own.
- The home page shows today, the next six days and your friends.
- Profiles have a photo and a bio. Without a photo, you get your initials on a color.

## Run it

You need Python 3.9 to 3.12 on macOS or Linux (on Windows, use WSL). Demo mode fills its own database with made-up people and events.

```bash
git clone https://github.com/aakashjariwala/Homie-Time.git
cd Homie-Time
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd 348-proj/hometime
python manage.py migrate --settings=hometime.demo_settings
python manage.py seed_demo --settings=hometime.demo_settings
python manage.py runserver --settings=hometime.demo_settings
```

Open http://localhost:8000 and log in as `demo` / `homietime`. To try adding a friend, use the username `leo`. Run `seed_demo` again to reset the data.

**To use it with your own data,** leave out `--settings` and skip `seed_demo`. That makes an empty `db.sqlite3`, and you sign up from the login page.

**To run the tests:** `python manage.py test hometime`

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/architecture-dark.svg">
  <img src="docs/readme/architecture-light.svg" alt="How the parts connect: the browser sends a session cookie, a signed-in check runs first, then a Django view reads and writes SQLite through the ORM. For Find Homie Time, the view also turns event times into positions on the timeline." width="100%">
</picture>

One Django app, in `348-proj/hometime/hometime/`, that sends finished HTML. The only JavaScript is the "are you sure?" before you delete something.

| Path | What it is |
|---|---|
| `models.py` | Three tables, `User`, `Friend` and `Event`, with indexes on usernames, event IDs and days. |
| `views.py` | One view per page. Pages check that you're signed in, and only an event's owner can change it. |
| `templates/` | The pages, with one shared layout and small pieces for avatars and event rows. |
| `templatetags/homie.py` | Initials, 12-hour times, and a color per event type. |
| `tests.py` | 13 tests for sign-in, events, friends, the timeline and profiles. GitHub Actions runs them on every pull request. |
| `demo_settings.py`, `management/commands/seed_demo.py` | Demo mode, on its own database. |
| `theme/static/css/app.css` | The whole 2026 design in one plain file, so there's no CSS build. The 2022 Tailwind setup is still in `theme/static_src/`, unused. |

## What was hard

- **Lining up two days.** The 2022 page showed two separate lists, so you had to work out the gaps yourself. Now the server turns each start and end time into a position and a height on one shared scale. It runs from 8 AM to 10 PM and stretches if either of you has something earlier or later.
- **Fixing passwords without locking anyone out.** We stored them as SHA-1 with no salt, which is quick to crack. You can't turn an old hash into a safer one without the password, so the app accepts the old one once, at your next login, and saves a salted one in its place.
- **Four people, one file.** Almost half of our 57 commits landed on one day, two days before we turned it in, and most of the app's logic lives in `views.py`. Bugs slipped through: the calendar page still said "Events for Day MM/DD/YYYY:" when we submitted it.

## 2026 remaster

The version we turned in is on the [`college`](../../tree/college) branch (tagged `college-final`). Since then I've given every page one shared layout and a dark theme, added the tests, and fixed these:

- **Privacy:** anyone signed in could edit or delete anyone's event by its ID, and logging out didn't end your session.
- **Calendar:** the month view and date picker did nothing, and deleting an event left you on an empty page, with no question first.
- **Events:** two people couldn't both have a "Gym" at 5:00, and an event could end before it started.
- **Pages:** they crashed if you weren't signed in, errors were bare text, and "success" popped up even when saving failed.
- **Profiles:** edits were saved through the page's address, so opening a certain link could change your profile. You could also add yourself as a friend.

## Limits

This is a class project to run on your own computer. **Don't put it online as it is:**

- Adding a friend needs no approval. Anyone who knows your username can see your events and your email.
- Debug mode is always on, and the secret key is a placeholder unless you set `DJANGO_SECRET_KEY`.

Smaller things:

- You find the gaps by eye. The app doesn't suggest times, and it compares two people at a time.
- Events don't repeat, so a weekly class has to be added for each day.
- On a phone-sized screen, the menu links are hidden. You get around from the home page.
- Days and times are saved as text, like in the 2022 version.

The first one to fix is friend requests, since that's what makes sharing a schedule safe.

## Team

Built in fall 2022 by four students. Who did what, from the commit history:

- **[Sujal Timilsina](https://github.com/Stimils02):** project setup, login and sign-up, friends, profiles, and merging everyone's work.
- **[Rebecca Williams](https://github.com/rwilliams4746):** the home and calendar pages, and most of the 2022 design.
- **Amrita Vivek:** events, from the database table to adding, editing and deleting them.
- **[Aakash Jariwala](https://github.com/aakashjariwala):** Find Homie Time, the page that compares two schedules. Then the 2026 remaster.
