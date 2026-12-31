# Nexora — Production-Ready Admin Dashboard

A full-stack e-commerce admin dashboard featuring a dark navy/black Dopamean-inspired UI, neon accents, Framer Motion animations, FastAPI + SQLAlchemy 2.x + PostgreSQL backend, JWT + RBAC + optional TOTP 2FA, and real-time SSE/WebSocket updates.

## Architecture

```mermaid
flowchart LR
  User[Browser / React 18 + Vite] -->|REST / SSE / WS| Nginx[Nginx Reverse Proxy :8080]
  Nginx -->|/api/v1| FastAPI[FastAPI Backend :8000]
  FastAPI -->|SQLAlchemy 2.x| Postgres[(PostgreSQL 16)]
  FastAPI -->|Optional Cache| Redis[(Redis 7)]
```

## Folder Structure

```text
nexora-admin/
├── backend/
│   ├── alembic/             # Database migrations
│   ├── app/
│   │   ├── api/routes/      # Modular FastAPI routers
│   │   ├── core/            # Config, JWT/TOTP security, RBAC deps, SSE/WS broadcaster
│   │   ├── db/              # SQLAlchemy 2.x models & session
│   │   ├── schemas/         # Pydantic v2 request/response schemas
│   │   └── main.py          # FastAPI entrypoint (/docs, /health, /api/v1)
│   ├── tests/               # Pytest API & RBAC test suite
│   ├── Dockerfile
│   ├── requirements.txt
│   └── seed.py              # Idempotent demo data seeder
├── frontend/
│   ├── src/
│   │   ├── components/      # Layout (Sidebar, Header) & Dashboard widgets
│   │   ├── lib/             # API client, AuthContext, Framer Motion variants
│   │   ├── pages/           # Dashboard, Orders, Customers, Products, Analytics, etc.
│   │   └── types/           # TypeScript interfaces
│   ├── Dockerfile
│   └── nginx.conf
├── docker-compose.yml
└── .env.example
```

## Demo Login Credentials

| Role | Email | Password |
| :--- | :--- | :--- |
| **Admin** | `admin@nexora.io` | `Admin@1234` |
| **Manager** | `manager@nexora.io` | `Manager@1234` |
| **Support** | `support@nexora.io` | `Support@1234` |

## Quick Start (Docker Compose)

1. Copy `.env.example` to `.env` and update `SECRET_KEY` for production.
2. Start all services:
   ```bash
   docker compose up --build -d
   ```
3. Open the application:
   - **Frontend Dashboard**: `http://localhost:8080`
   - **Swagger API Docs**: `http://localhost:8000/docs`

## Local Development (Without Docker)

### Backend
```bash
cd backend
python -m venv .venv
# Activate .venv, then:
pip install -r requirements.txt
alembic upgrade head
python seed.py
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Ubuntu Production Deployment Guide

1. Install Docker & Docker Compose plugin on Ubuntu 22.04/24.04:
   ```bash
   sudo apt update && sudo apt install -y docker.io docker-compose-v2
   ```
2. Clone the repository and configure `.env` with a strong `SECRET_KEY` and PostgreSQL password.
3. Run `docker compose up --build -d`.
4. Place Caddy or Certbot/Nginx in front of port `8080` for TLS/HTTPS termination.

## Acceptance Checklist

- [x] Dark navy/black theme (`#0B0F19`, `#111827`) with neon blue/purple/green/pink/orange accents
- [x] Left sidebar with Nexora logo, 9 nav items, Messages badge (8), Upgrade to Pro card, Dark switcher, animated active pill
- [x] Top header with `Ctrl/Cmd + K` search, date range selector, notification bell (12), messages (8), John Doe profile
- [x] 4 KPI cards with count-up numbers & animated sparklines
- [x] Animated Revenue Overview area chart, Orders by Status bar chart, Traffic by Source donut chart
- [x] Recent Orders table, Top Categories progress bars, Live SSE Activity Feed, June 2024 Schedule, Interactive Tasks
- [x] Full admin pages (Orders, Customers, Products, Analytics, Messages, Finance, Reports CSV export, Settings & Audit Log)
- [x] JWT + Refresh Token + RBAC (Admin/Manager/Support) + TOTP 2FA endpoints
