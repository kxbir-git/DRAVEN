# DRAVEN — Heavyweight Streetwear & Admin Dashboard

Complete full-stack clothing brand e-commerce website and analytics admin dashboard inside `DRAVEN/`.

## Project Structure

- `elvntee_clone/` — **DRAVEN Storefront** (Django 5, Tailwind CSS, Cart, Checkout, Orders, Accounts, Django Admin)
- `admin-dashboard/` — **DRAVEN Admin Dashboard** (FastAPI + SQLAlchemy 2.x + React 18 + TypeScript + Framer Motion + Recharts)
- `start-draven.ps1` — One-click Windows PowerShell launcher for all 3 servers

## Quick Start (Windows)

Run from `DRAVEN/`:
```powershell
.\start-draven.ps1
```

Or start each service manually:
1. **Storefront**: `cd elvntee_clone; .\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8001` -> http://127.0.0.1:8001
2. **Admin Backend**: `cd admin-dashboard\backend; .\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000` -> http://127.0.0.1:8000/docs
3. **Admin Frontend**: `cd admin-dashboard\frontend; npm run dev` -> http://localhost:5173

## Admin Dashboard Demo Credentials
- **Admin**: `admin@nexora.io` / `Admin@1234`
- **Manager**: `manager@nexora.io` / `Manager@1234`
- **Support**: `support@nexora.io` / `Support@1234`
