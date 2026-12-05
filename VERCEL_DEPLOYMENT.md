<<<<<<< HEAD
# Deploying on Vercel (Neon PostgreSQL only)

One database: **PostgreSQL (Neon)**. Page data *and* uploaded images / resume are stored in it
(`portfolio_storedasset` table). No S3, Cloudinary, SQLite or local media folder.

## 1. Neon
Create a project, copy the **pooled** connection string (host contains `-pooler`, ends with `?sslmode=require`).

## 2. Create the tables (once, from your computer)
Vercel does not run migrations for you.
```bash
python -m venv venv && source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
export DATABASE_URL="postgresql://...neon.tech/DBNAME?sslmode=require"     # Windows (cmd): set DATABASE_URL=...
export DJANGO_SECRET_KEY="anything-local"
python manage.py migrate                                # also creates the login lock-out cache table
python manage.py create_dashboard_admin --username YOU --email you@example.com
python manage.py seed_demo                              # optional demo content
```
Run `migrate` again after every update that adds a migration.

## 3. Vercel
1. Push the folder that contains `manage.py`, `vercel.json` and `api/` to GitHub.
2. Vercel > Add New > Project > import the repo. Framework Preset: **Other**. If the repo has an extra
   top-level folder, set **Root Directory** to the one with `manage.py`. Leave the build settings empty.
3. Environment Variables: `DATABASE_URL`, `DJANGO_SECRET_KEY` (required). Optional: `DJANGO_ALLOWED_HOSTS`,
   `DJANGO_CSRF_TRUSTED_ORIGINS` (custom domain), the `EMAIL_*` group, `ANALYTICS_ENABLED`.
4. Deploy. Website: `/`   Admin panel: `/admin/` (login at `/admin/login/`; old `/dashboard/...` links redirect there)

How it works: `vercel.json` sends page requests to `api/index.py` (the Django WSGI app). CSS/JS/images in
`public/static/` are served by Vercel's CDN directly (they never wake the Python function, which is what made pages slow).
**After you edit any CSS/JS file, run `python manage.py collectstatic --noinput` and commit `public/static/`.**

### Make it fast: put the function next to the database
Every page makes several database queries. If the function is in the USA and Neon is in India/Singapore, each query
adds 200+ ms. `vercel.json` has `"regions": ["sin1"]` (Singapore). Open Neon > your project and check its region, then set
the matching Vercel region: Singapore `sin1`, Mumbai `bom1`, Frankfurt `fra1`, N. Virginia `iad1`, Oregon `pdx1`.
Neon's free plan also sleeps after 5 idle minutes; the first request after that takes ~1-2 s, later ones are fast.

## 4. Upload limits (Vercel)
Vercel rejects any request over **4.5 MB**, so each upload is limited to **4 MB**.
The dashboard automatically shrinks large JPG/PNG/WebP images in the browser (max 2000 px, saved as WebP), so normal
screenshots and photos just work. If one *save* carries more than about 4 MB of files in total, you are asked to
upload fewer at a time. Uploaded files are cached for a year by the browser and Vercel's CDN, so images do not hit the database on every view.
Neon's free plan has 0.5 GB of storage: compressed images keep you far below that.

## 5. Email replies
Set the `EMAIL_*` variables (Gmail: App Password). Without them the dashboard offers a normal `mailto:` link.

## 6. Troubleshooting
| You see | Cause / fix |
|---|---|
| 500 on every page, log says `DATABASE_URL is missing` / `DJANGO_SECRET_KEY is missing` | add the variable in Vercel, then **Redeploy** |
| 500, `relation "portfolio_..." does not exist` | run `python manage.py migrate` (step 2) |
| 400 `DisallowedHost` | custom domain missing from `DJANGO_ALLOWED_HOSTS` |
| 403 CSRF failed on login / contact form | custom domain missing from `DJANGO_CSRF_TRUSTED_ORIGINS` |
| Page has no CSS | `public/static/` missing: run `python manage.py collectstatic --noinput`, commit, redeploy |
| `413 FUNCTION_PAYLOAD_TOO_LARGE` on upload | more than ~4.5 MB in one save; upload fewer files at once |
| Login says "too many attempts" | wait 15 minutes (5 wrong passwords) |

## 7. Privacy notes
Analytics store only: a salted hash of a random cookie value, page, device/browser/OS, traffic source and time.
No names, emails or IP addresses. Two first-party cookies are set (`pf_vid` 1 year, `pf_visit` per session);
depending on your visitors' countries you may want a cookie notice. `ANALYTICS_ENABLED=0` turns tracking off.
=======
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
>>>>>>> 7cc3f548e500b0e1ad4356e84f481be16f2a890a
