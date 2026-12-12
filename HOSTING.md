# Hosting this for other people

Two modes, same app:

| | Local (default) | Hosted |
|---|---|---|
| Start | `start.bat` | `LC_HOSTED=1` (see below) |
| Accounts | none | sign up / sign in (scrypt hashes, HttpOnly session cookie), change password, delete account |
| Where code runs | a worker process on your PC | **the visitor's browser** (Pyodide, in a Web Worker) |
| Data | `app/data/lcapp.db` | one SQLite file per user in `app/data/users/` |

The hosted server never runs anyone's code, so a stranger can't touch your machine or the host.
Hidden tests are sent to the visitor's browser to be judged there, so a determined user could read them. That is fine for practice, not for a graded exam.

## Run hosted

```
pip install -r app/requirements.txt gunicorn
set LC_HOSTED=1            (Linux/Mac: export LC_HOSTED=1)
set LC_DATA=D:\lcdata      (optional: where the databases go)
gunicorn -w 2 -b 0.0.0.0:8000 --chdir app server:app
```

Put it behind HTTPS (Render, Fly.io, Railway, a VPS with Caddy). The session cookie is marked Secure automatically when HTTPS is used.
Other settings: `LC_ALLOWED_HOSTS=yourdomain.com` limits which Host headers are accepted.

## Free hosting notes

- Free tiers (Render, Fly, Railway, Hugging Face Spaces with Docker) usually have a disk that is wiped on redeploy or sleep. Progress in `LC_DATA` would then be lost. Mount a persistent volume, or move to a paid disk when you have real users.
- The Python engine (Pyodide) is served from `app/static/vendor/pyodide` (about 13 MB), so no outside CDN is needed.
- Problems are rows in `app/data/problems.db`. To add or change some, put their `problem.json` folders next to `app/` and restart (the server imports them at start); users cannot add problems in hosted mode. Back up `app/data/` to back up everything.

## Honest limits

- Results are judged in the visitor's browser, so someone technical can fake an "Accepted". That only changes their own progress. Do not use hosted mode for rankings or prizes without moving judging server-side (in a sandbox).
- Behind a reverse proxy, set `LC_TRUST_PROXY=1` so the login throttle uses the address the proxy appends to `X-Forwarded-For`. Without it that header is ignored (clients can forge it).
- `LC_AUTH=1` without `LC_HOSTED=1` keeps server-side execution with several accounts. Use that only for people you trust, because their code runs on your machine.
