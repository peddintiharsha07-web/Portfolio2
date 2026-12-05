# Portfolio Management Platform

Django + PostgreSQL (Neon) portfolio with a custom dashboard, visitor/click analytics and a contact inbox.
Uploads (images, resume) are stored inside PostgreSQL. Deploys on Vercel.

## Run locally
```bash
python -m venv venv && source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # set DATABASE_URL (Neon or a local PostgreSQL) and DJANGO_DEBUG=1
python manage.py migrate
python manage.py create_dashboard_admin --username YOU --email you@example.com
python manage.py seed_demo  # optional demo content
python manage.py runserver
```
- Website: http://127.0.0.1:8000/
- Admin panel: http://127.0.0.1:8000/admin/ (there is no built-in Django admin; this custom panel replaces it)

## What is where
- `portfolio/` public site, models, PostgreSQL file storage (`storage.py`, `file_views.py`)
- `dashboard/` the staff-only CMS
- `analytics/` anonymous visitor and click tracking
- `api/index.py` + `vercel.json` Vercel entry point; `public/static/` = collected static files (run `python manage.py collectstatic --noinput` after editing CSS/JS)

## Deploy
See `VERCEL_DEPLOYMENT.md` (Neon setup, environment variables, upload limits, troubleshooting).

## Themes
Light/dark toggle for visitors; the colour theme is chosen by the admin (Website Settings) and applies to everyone.
To add a colour: add `[data-color=teal]{--accent:..;--accent2:..}` in `portfolio/static/portfolio/css/style.css`
and the name in `SiteSettings.COLORS` (`portfolio/models.py`), then run `makemigrations`.
