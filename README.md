# Banking Management System

Educational banking simulator using Python 3.10+, FastAPI, SQLAlchemy and HTML/CSS/JavaScript. Never use real credentials or money.

## Local setup

From the repository root in Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn backend.app.main:app --reload
```

Git Bash activation: `source venv/Scripts/activate`.

Open http://127.0.0.1:8000 for the application, or http://127.0.0.1:8000/docs for API documentation. SQLite is created automatically. Register two fictional customers to try transfers. The local signing key is generated on startup unless SECRET_KEY is set; restarting can invalidate sessions.

## Deployment

The Render configuration requires a separately provisioned PostgreSQL database. Set DATABASE_URL to its connection string and use a generated SECRET_KEY. Environment variables must be set in the shell or hosting dashboard; .env.example is documentation, not automatically loaded. Check provider pricing before deployment.

## Source guide

- database.py: engine and session
- models.py: database tables
- schemas.py: input validation
- security.py: password hashing and JWT
- services.py: banking operations
- main.py: API routes and static frontend
- frontend/: browser interface

See docs/PROJECT_OVERVIEW.md for scope and limitations. Automated testing belongs in a separate learning repository. Application runtime has not yet been verified.
