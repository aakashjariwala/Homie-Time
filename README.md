<div align="center">

<img src="348-proj/hometime/theme/static/icons/logo.png" alt="Homie Time logo" width="220">

# Homie Time

**A web app for finding time to hang out. Put your classes and plans on a calendar, add your friends, then pick a friend and a day to see both schedules side by side. Built by a team of four for CS 348 (databases) at Purdue, in Django and SQLite, remastered in 2026.**

[Run it](#run-it) · [How it works](#how-it-works) · [2026 remaster](#2026-remaster) · [Team](#team)

[![CI](https://github.com/aakashjariwala/Homie-Time/actions/workflows/ci.yml/badge.svg)](https://github.com/aakashjariwala/Homie-Time/actions/workflows/ci.yml)
![Django](https://img.shields.io/badge/Django_4-092E20?logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)

<img src="docs/readme/hero.png" alt="The calendar page: upcoming events grouped by day, each with a colored type tag and Edit and Delete buttons, next to a month calendar with dots on days that have events" width="100%">

</div>

<sub>Screenshots use the demo data from <code>seed_demo</code>: made-up people and events.</sub>

> **This is the 2026 remaster.** The version we turned in for CS 348 is kept unchanged on the [`college` branch](https://github.com/aakashjariwala/Homie-Time/tree/college) (tag `college-final`). [What changed](#2026-remaster).

## What it does

- **Your calendar.** Add events with a type, day, start and end time, and notes. The calendar page lists them by day, with a month view: pick a day to see only that day.
- **Homies.** Add friends by username, open their profile, or remove them.
- **Find Homie Time.** Pick a friend and a day, and see both schedules on one timeline, so the gaps where you're both free stand out.
- **Accounts and profiles.** Sign up, log in, and edit your name, email, bio and profile picture.

<p align="center">
  <img src="docs/readme/findtime.png" alt="Find Homie Time: your day and Maya's day on one timeline from 8 AM to 10 PM, with each event as a colored block" width="49%">
  <img src="docs/readme/home.png" alt="Home: today's events, the next six days, shortcuts to Find Homie Time, New event and Homies, and your homies' avatars" width="49%">
</p>

## Demo

<img src="docs/readme/demo.gif" alt="Logging in, opening the calendar and picking today, then comparing the day with Maya on Find Homie Time" width="100%">

## Run it

Needs Python 3.9+.

```bash
cd 348-proj/hometime
pip install -r ../../requirements.txt

# Demo mode: its own SQLite file (demo.sqlite3) with made-up people and events
python manage.py migrate --settings=hometime.demo_settings
python manage.py seed_demo --settings=hometime.demo_settings
python manage.py runserver --settings=hometime.demo_settings
```

Open http://localhost:8000 and log in as `demo` / `homietime`. Run `seed_demo` again any time to reset the demo data.

Without `--settings`, the app uses the `db.sqlite3` file from the course.

It runs with a placeholder secret key on your machine. Anywhere else, set `DJANGO_SECRET_KEY`.

Run the tests with `python manage.py test hometime`.

The 2026 pages are styled by one plain stylesheet, `theme/static/css/app.css`, so there's no CSS build step. (The Tailwind setup from 2022 is still in `theme/static_src/`, but the new pages don't use it.)

## How it works

A single Django app (`348-proj/hometime/hometime/`) with server-rendered templates.

| Path | What it is |
|---|---|
| `models.py` | Three tables: `User`, `Friend` and `Event`, with indexes on usernames, event IDs and days. |
| `views.py` | One view per page: login and sign-up, profile, calendar (create, edit, delete events), friends and Find Homie Time. Pages check you're signed in, events can only be changed by their owner, and writes run inside transactions. |
| `database_actions.py` | Raw SQL with parameterized queries (prepared statements), for inserting default users. |
| `templates/` | The pages. They share one layout (`layout.html`) with the top bar, and small partials for avatars and event rows. |
| `templatetags/homie.py` | Template filters: initials avatars, 12-hour times and a color per event type. |
| `tests.py` | Django tests for sign-in, events, homies, Find Homie Time and the profile. |
| `migrations/` | The schema's history over the semester. |
| `management/commands/seed_demo.py`, `demo_settings.py` | Demo mode: a separate database filled with sample data. |

## 2026 remaster

In 2026 I came back to this project to fix what was broken and give it a UI I'd want to show. No new features: the same pages, working properly.

**Bugs fixed**

- The calendar page said "Events for Day MM/DD/YYYY:" because the placeholder was never filled in, and its month calendar and date picker did nothing. The month view is now built on the server, shows which days have events, and picking a day lists only that day.
- Deleting an event loaded an empty calendar page, and it happened on a plain link with no confirmation. It's now a confirmed form that sends you back where you were.
- Anyone signed in could edit or delete anyone's event by its ID. Events can now only be changed by their owner.
- Pages crashed if you weren't signed in, and Log out didn't end the session.
- Errors were bare text pages ("you got played fool"). They're now shown inline on the form.
- The "success" pop-ups appeared as soon as you clicked, before the server answered, even when it failed.
- Two people couldn't both have a "Gym" event at 5:00, because the duplicate check spanned every user. An event could also end before it started.
- You could add yourself as a friend.
- Profile edits were saved through the page's URL, so loading the profile with the right query string changed it.
- Passwords were stored as unsalted SHA-1. New passwords use Django's salted hasher, and old ones are upgraded the next time that person signs in.

**UI**

One layout for every page, with a top bar (Home, Calendar, Homies, Find time, New event, your avatar, Log out) and a dark theme in the logo's green. Events get a color per type, people without a photo get an initials avatar, and Find Homie Time shows both days on one hour-by-hour timeline instead of two lists.

**Tested**

13 Django tests cover sign-in and sign-up, the calendar's day view, creating, editing and deleting events (including someone else's), adding and removing homies, Find Homie Time and the profile. CI runs them on every push.

**Still rough**

- Friends are one-way: adding someone lets you see their events without them adding you back.
- Event days and times are stored as text, as in the original schema.
- The settings file still has `DEBUG = True` and a development secret key unless you set `DJANGO_SECRET_KEY`, and it has only ever run locally.
- An early 2022 copy of the project is still in the top-level `hometime/` folder, unused.

## Team

Built in fall 2022 by [Sujal Timilsina](https://github.com/Stimils02), [Rebecca Williams](https://github.com/rwilliams4746), Amrita Vivek and Aakash Jariwala. I worked across the frontend and backend. In 2026 I did the remaster above on my own.
