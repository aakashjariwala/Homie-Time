<div align="center">

<img src="348-proj/hometime/theme/static/icons/logo.png" alt="Homie Time logo" width="220">

# Homie Time

**A web app for finding time to hang out. Put your classes and plans on a calendar, add your friends, then pick a friend and a day to see both schedules side by side. Built by a team of four for CS 348 (databases) at Purdue, in Django, SQLite and Tailwind.**

[Run it](#run-it) · [How it works](#how-it-works) · [Team](#team)

[![CI](https://github.com/aakashjariwala/Homie-Time/actions/workflows/ci.yml/badge.svg)](https://github.com/aakashjariwala/Homie-Time/actions/workflows/ci.yml)
![Django](https://img.shields.io/badge/Django_4-092E20?logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?logo=tailwindcss&logoColor=white)

<img src="docs/readme/hero.png" alt="View Calendar: a list of the week's events with Edit and Delete buttons, next to a month calendar" width="100%">

</div>

<sub>Screenshots use the demo data from <code>seed_demo</code>: made-up people and events.</sub>

## What it does

- **Your calendar.** Add events with a type, day, start and end time, and notes. Edit or delete them from the calendar page.
- **Homies.** Add friends by username, open their profile, or remove them.
- **Find Homie Time.** Pick a friend and a day, and see your events and theirs next to each other, so you can spot when you're both free.
- **Accounts and profiles.** Sign up, log in, and edit your name, email, bio and profile picture.

<p align="center">
  <img src="docs/readme/findtime.png" alt="Find Homie Time: your events and a friend's events for the same day, side by side" width="49%">
  <img src="docs/readme/homies.png" alt="Friends: a list of homies with Delete buttons and a form to add a friend by username" width="49%">
</p>

## Demo

<img src="docs/readme/demo.gif" alt="Logging in, opening the calendar, the friends list, then comparing schedules with a friend on Find Homie Time" width="100%">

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

The Tailwind CSS is already built into `theme/static/css/dist/`. To change styles, run `npm install` and `npm run dev` in `theme/static_src/`.

## How it works

A single Django app (`348-proj/hometime/hometime/`) with server-rendered templates.

| Path | What it is |
|---|---|
| `models.py` | Three tables: `User`, `Friend` and `Event`, with indexes on usernames, event IDs and days. |
| `views.py` | One view per page: login and sign-up, profile, calendar (create, edit, delete events), friends and Find Homie Time. Writes run inside transactions. |
| `database_actions.py` | Raw SQL with parameterized queries (prepared statements), for inserting default users. |
| `templates/` | The pages, styled with Tailwind (via `django-tailwind`) and some page CSS. |
| `migrations/` | The schema's history over the semester. |
| `management/commands/seed_demo.py`, `demo_settings.py` | Demo mode: a separate database filled with sample data. |

Known limits, since it was a class project: passwords are hashed with unsalted SHA-1 instead of Django's auth system, the settings file has a development secret key and `DEBUG = True`, and it was only ever run locally.

## Team

Built in fall 2022 by [Sujal Timilsina](https://github.com/Stimils02), [Rebecca Williams](https://github.com/rwilliams4746), Amrita Vivek and Aakash Jariwala. I worked across the frontend and backend.
