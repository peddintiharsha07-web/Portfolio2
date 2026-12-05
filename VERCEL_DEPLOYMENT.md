# Deploying the Portfolio Management Platform

One database only: **PostgreSQL** (Neon). Uploaded images and the resume are stored in the same database
(`portfolio_storedasset`), so nothing is lost on redeploy. No SQLite, Cloudinary, Supabase or Redis is used.

## 1. Environment variables
See `.env.example`. Required: `DATABASE_URL`, `DJANGO_SECRET_KEY` (Vercel), `DJANGO_ALLOWED_HOSTS`,
`DJANGO_CSRF_TRUSTED_ORIGINS`. Optional: the `EMAIL_*` group (replying to messages) and `ANALYTICS_ENABLED`.
The app refuses to start if `DATABASE_URL` is missing or is not PostgreSQL, and it never falls back to another database.

## 2. First deploy / update
```
pip install -r requirements.txt
python manage.py migrate            # additive only: keeps all existing rows
python manage.py create_dashboard_admin --username YOU --email you@example.com   # asks for the password
python manage.py test               # optional: needs a PostgreSQL role allowed to CREATE DATABASE
```
Existing superusers keep working: any active user with `is_staff` can sign in at `/dashboard/login/`.
The old `/admin/` panel has been removed on purpose.

## 3. Vercel
Import the repo, set Root Directory to the folder with `manage.py`, add the environment variables, deploy.
Run `migrate` once against the Neon database (from your machine with `DATABASE_URL` set).

## 4. Email replies
Set the `EMAIL_*` variables (Gmail: use an App Password). Without them the dashboard says plainly that email is
not configured and offers a normal `mailto:` link instead.

## 5. Privacy notes
Analytics store only: a salted hash of a random cookie value, page, device/browser/OS, traffic source and time.
No names, emails or IP addresses. Two first-party cookies are set (`pf_vid` 1 year, `pf_visit` per session);
depending on your visitors' countries you may want a short cookie notice. Set `ANALYTICS_ENABLED=0` to turn tracking off.
