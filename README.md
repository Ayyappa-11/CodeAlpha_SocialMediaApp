# Loopline — Mini Social Media Platform

CodeAlpha Internship — Task 2 (Full Stack Development)

A Django-based mini social media app with profiles, posts, comments, likes,
and a follow system. Built with the same attention to abuse-resistance as
Task 1 — every mutation (like, follow, delete) is checked server-side, with
database-level constraints backing up the application logic, not replacing
it.

## Features

- User registration/login (Django's built-in auth)
- Profiles with bio, avatar, and post/follower/following counts
- Create posts (text + optional image)
- Follow/unfollow other users
- Personalized feed (posts from people you follow, plus your own)
- Like/unlike posts (instant toggle via AJAX, no page reload)
- Comment on posts
- Delete your own posts/comments (not anyone else's)

## Tech Stack

- **Backend:** Django 6.0 (Python)
- **Frontend:** Django templates + vanilla CSS + minimal JS (fetch API for like/follow toggles)
- **Database:** SQLite (dev) — swappable to Postgres/MySQL via `DATABASES` in settings
- **Auth:** Django's built-in auth system

## Setup

```bash
# 1. Clone and enter the repo
git clone <your-repo-url>
cd social_repo

# 2. Create a virtual environment
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Apply migrations
python manage.py migrate

# 5. (Optional) Seed demo users, posts, follows, likes, comments
python manage.py shell < seed_data.py
# Demo login: alex / priya / sam / nina, password for all: ZxT9mQp2vL
# Admin login: admin / admin12345

# 6. Run the dev server
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` for the feed and
`http://127.0.0.1:8000/admin/` for the admin panel.

## Project Structure

```
social_repo/
├── social_project/         # Django project settings/urls
├── social/
│   ├── models.py           # Profile, Post, Comment, Like, Follow
│   ├── views.py            # Feed, profile, post/comment CRUD, like/follow toggles
│   ├── urls.py
│   ├── admin.py
│   ├── templates/social/   # Feed, profile, post detail templates
│   ├── static/css/         # Stylesheet
│   └── static/js/app.js    # Like/follow AJAX
├── seed_data.py             # Demo data loader
├── requirements.txt
└── manage.py
```

## Security Design Decisions

**1. Like and Follow uniqueness is enforced at the database level, not just in view logic.**
`Like` has `unique_together = ("user", "post")`; `Follow` has
`unique_together = ("follower", "following")`. This makes double-liking or
double-following **structurally impossible** — even under concurrent
requests racing each other, the database itself rejects the second insert.
This was tested with 5 simultaneous like requests fired at once; the
database never recorded more than one `Like` row for a single user/post
pair, regardless of how the toggle responses interleaved.

**2. Self-follow is blocked by both a DB constraint and an application check.**
A `CheckConstraint` on the `Follow` model makes `follower == following`
impossible to insert at all, and the view also checks this explicitly
before hitting the database, returning a clean error rather than a raw
integrity error.

**3. Every delete action checks ownership in the query itself.**
`post_delete` and `comment_delete` use
`get_object_or_404(Model, pk=pk, author=request.user)` — not a separate
"fetch then check" step. A user can never delete another user's post or
comment, even by guessing/incrementing IDs. A mismatched ID returns a
plain 404, not a permission-denied error, so it doesn't even confirm the
object exists.

**4. XSS is prevented by Django's template auto-escaping.**
Post and comment content is rendered through `{{ }}` template variables,
which Django escapes by default — a comment containing `<script>` tags is
displayed as inert text, not executed. No content is marked `|safe`
anywhere in the templates.

**5. Feed queries use `select_related`/`prefetch_related` from the start.**
Avoids the N+1 query problem (one extra DB hit per post for its author,
per post for its likes) that's invisible with a handful of test posts and
becomes a real scalability problem as the platform grows.

**6. Content length is enforced server-side, not just via HTML `maxlength`.**
Posts are capped at 2000 characters, comments at 500 — checked in the view
itself, since HTML attributes are a UX nicety a client can bypass entirely.

**7. CSRF protection on every state-changing request**, including the
AJAX like/follow calls — the JS reads the CSRF cookie and sends it as a
header on each `fetch()` call.

## What This Doesn't Cover (Out of Scope for Task 2)

- No real-time updates (new posts/likes from others require a refresh —
  no websockets/polling)
- No notifications system (e.g. "X liked your post")
- No rate limiting on likes/follows/posts (would matter at production scale
  to prevent spam bots)
- No automated test suite included in the repo (manual + scripted attack
  testing was used during development)
- `DEBUG = True` and the default `SECRET_KEY` are fine for local
  grading/demo but **must** be changed before any real deployment
