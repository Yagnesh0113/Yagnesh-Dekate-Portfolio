# Yagnesh Dekate — Django + DRF Portfolio

A portfolio website built with **Django, Django REST Framework, HTML, CSS and vanilla JavaScript + Axios**. React is not used.

## Architecture

- Django/DRF provides JSON APIs only. No `render()` calls or HTML templates in API views.
- `frontend/` is a separate static website. Run it with VS Code Live Server or another static server.
- Public portfolio data is stored in the database and loaded with Axios.
- Contact submissions are saved in the database and an email notification is attempted using SMTP.
- Resume PDF is generated dynamically from the current database data when `/api/resume/` is opened. The PDF is generated in memory and is **not saved as a PDF file**. It includes at most the five latest projects marked `Show on resume`.
- Manage content through Django Admin at `/django-admin/`. Add/edit projects, skills, profile, experience, education and view contact messages.

## 1. Backend setup (Windows PowerShell)

```powershell
cd yagnesh_django_portfolio
py -m venv venv
.env\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env`:
- Set a strong `SECRET_KEY`.
- Set `ADMIN_NOTIFICATION_EMAIL` to the email address where contact notifications should arrive.
- For Gmail, enable 2-Step Verification and create a Google **App Password**. Put that app password in `EMAIL_HOST_PASSWORD` (not your normal Gmail password).
- Set `EMAIL_HOST_USER` and `DEFAULT_FROM_EMAIL`.

Then run:

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_portfolio
python manage.py runserver
```

Backend: `http://127.0.0.1:8000`
Admin: `http://127.0.0.1:8000/django-admin/`
Public API: `http://127.0.0.1:8000/api/portfolio/`
Generated resume: `http://127.0.0.1:8000/api/resume/`

## 2. Add your portfolio content

Log in to Django Admin and add:
1. **Profile**: create one profile row. The default values include your name, location, email and phone. Add your real LinkedIn/GitHub URLs and refine the summary.
2. **Skills**: add/update skills and categories.
3. **Projects**: add each project. Set `Is published` to show it on the website. Set `Show on resume` for projects eligible for the resume. Mark important projects `Is featured`; the resume selects up to five.
4. **Experience** and **Education**: add entries in the order you want displayed.

Run `python manage.py seed_portfolio` once to add editable starter profile, skills, experience, education and five starter projects. Some project descriptions (especially Afisado and Scrolly) are placeholders: correct them and add your real GitHub/live links before publishing. The profile facts are based on the resume last shared.

## 3. Run the frontend

Open a second PowerShell window:

```powershell
cd yagnesh_django_portfolio\frontend
py -m http.server 5500
```

Open `http://127.0.0.1:5500`.

You can also open the `frontend` folder in VS Code and use Live Server. The Axios API base URL is configured at the top of `frontend/js/app.js`.

## 4. API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/portfolio/` | Profile, skills, projects, experience, education |
| POST | `/api/contact/` | Save contact form and email notification |
| GET | `/api/resume/` | Generate PDF in memory |
| GET/PUT | `/api/manage/profile/` | Admin profile API |
| GET/POST | `/api/manage/skills/` | Admin skill API |
| GET/PUT/DELETE | `/api/manage/skills/<id>/` | Edit/delete skill |
| GET/POST | `/api/manage/projects/` | Admin project API |
| GET/PUT/DELETE | `/api/manage/projects/<id>/` | Edit/delete project |
| GET/POST | `/api/manage/experience/` | Admin experience API |
| GET/POST | `/api/manage/education/` | Admin education API |

The management APIs require an authenticated Django staff/superuser session. The Django Admin interface is the ready-to-use management page; these APIs are available for a custom dashboard later.

## 5. Important production checklist

- Set `DEBUG=False`, a strong `SECRET_KEY`, and real `ALLOWED_HOSTS`.
- Use PostgreSQL instead of SQLite for production.
- Serve the frontend over HTTPS and update `FRONTEND_ORIGIN` and `API_BASE`.
- Configure SMTP credentials securely; never commit `.env`.
- Add rate limiting / CAPTCHA to the public contact endpoint before production.
- Back up the database. Contact submissions are stored there even if SMTP delivery is temporarily unavailable.
- Use a proper production server (Gunicorn + Nginx) and `collectstatic`.

## Note about notifications

The contact form stores every message first. It then attempts to send an email to `ADMIN_NOTIFICATION_EMAIL`. If SMTP is not configured, the message still appears under **Contact messages** in Django Admin.
