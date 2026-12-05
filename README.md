# Django Portfolio

A Django portfolio site with a staff-only management dashboard, PostgreSQL-backed uploads, and visitor analytics.

## Requirements

- Python
- PostgreSQL (the application does not fall back to SQLite)

## Local setup (Windows PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set `DATABASE_URL` to your PostgreSQL connection string and `DJANGO_SECRET_KEY` to a
private random value. Then initialize the database and create a staff account:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo
python manage.py runserver
```

`seed_demo` is optional. Open the public site at http://127.0.0.1:8000/ and the dashboard at
http://127.0.0.1:8000/admin/.

## Dashboard

The custom dashboard is available to active staff users at `/admin/`. It manages portfolio content,
site settings, contact messages, and visitor/click analytics.

## Deployment

See [VERCEL_DEPLOYMENT.md](./VERCEL_DEPLOYMENT.md) for deployment instructions. Uploaded files are stored
in PostgreSQL; after deploying a migration, run `python manage.py migrate` against the production database.

When dashboard or portfolio CSS/JavaScript changes, run:

```powershell
python manage.py collectstatic --noinput
```

Commit the updated `public/static/` assets for Vercel deployment.
