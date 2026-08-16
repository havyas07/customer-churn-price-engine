# Docker Deployment & Containerization Guide

Production-ready container orchestration guide for the **Customer Churn & Price Elasticity Decision Engine**.

---

## 1. System Architecture

```
                    Docker Compose (churn-engine-network)
                                       |
         +-----------------------------+-----------------------------+
         |                             |                             |
         v                             v                             v
    PostgreSQL                      FastAPI                        React
  (postgres:5432)                (backend:8000)                (frontend:5173)
         |                             |                              |
  healthcheck: pg_isready        depends_on: postgres healthy     Nginx serving SPA
         |                             |                              |
         +-----------------------------+                              v
         | (persistent volume)         |                       Browser calls
  postgres_data:/var/lib/postgresql/data  +-- ML models (joblib)  https://customer-churn-price-engine.onrender.com
```

---

## 2. Containerized Services & Host Ports

| Service Name | Docker Container | Image / Build | Container Port | Exposed Host Port | Service Role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`postgres`** | `churn_engine_postgres` | `postgres:16-alpine` | `5432` | `5432` | Relational Database & persistent volume storage |
| **`backend`** | `churn_engine_backend` | `Dockerfile.backend` (Python 3.11-slim) | `8000` | `8000` | FastAPI Backend, Alembic migrations, & ML models |
| **`frontend`** | `churn_engine_frontend` | `Dockerfile.frontend` (Node + Nginx) | `80` | `5173` | Production React SPA served via Nginx |

---

## 3. Quick Start (Single Command Deployment)

Ensure [Docker Desktop](https://www.docker.com/products/docker-desktop/) is installed and running.

```bash
# 1. Clone or navigate to the project directory
cd customer-churn-price-engine

# 2. Build images and start all containerized services in background
docker compose up --build -d

# 3. View container health and status
docker compose ps
```

### Access Points

- **React Dashboard**: [http://localhost:5173](http://localhost:5173)
- **FastAPI API Root**: [https://customer-churn-price-engine.onrender.com](https://customer-churn-price-engine.onrender.com)
- **Interactive Swagger Documentation**: [https://customer-churn-price-engine.onrender.com/docs](https://customer-churn-price-engine.onrender.com/docs)
- **Application Health Check**: [https://customer-churn-price-engine.onrender.com/health](https://customer-churn-price-engine.onrender.com/health)

---

## 4. Automated Startup Workflow

When `docker compose up --build` is executed, the following sequence takes place automatically:

1. **PostgreSQL Container (`postgres`)**:
   - Starts PostgreSQL 16 server.
   - Runs `pg_isready` healthcheck every 5 seconds until ready.
2. **Backend Container (`backend`)**:
   - Waits for `postgres` container to report `healthy`.
   - `entrypoint.sh` verifies direct TCP connection to `postgres:5432`.
   - Executes Alembic database migrations (`alembic upgrade head`).
   - Executes idempotent CSV data loader (`python -m database.loader`), populating 10,000 customers, 50 products, and 120,000 transactions without duplicate records.
   - Pre-loads Joblib ML models into memory (`models/churn_model.joblib` and `models/elasticity_model.joblib`).
   - Launches Uvicorn ASGI server on `0.0.0.0:8000`.
3. **Frontend Container (`frontend`)**:
   - Multi-stage build compiles React static assets using Vite (`npm run build`).
   - Nginx copies built artifacts to `/usr/share/nginx/html`.
   - Serves React SPA on host port `5173` with client-side SPA route fallbacks (`try_files $uri $uri/ /index.html;`).

---

## 5. Database Persistence & Shutdown Commands

### Stop Containers (Preserving Database Data)

```bash
docker compose down
```

> **Data Safety Note**: `docker compose down` preserves the `postgres_data` volume. Next time you run `docker compose up`, all customer records, transactions, and settings remain completely intact.

### Destroy Containers & Reset Database Volume

```bash
docker compose down -v
```

> [!WARNING]
> `docker compose down -v` permanently removes the `postgres_data` volume and erases all database records. Running `docker compose up` afterwards will re-create the schema and re-ingest initial CSV files.

---

## 6. Logs & Diagnostics

```bash
# View combined logs from all containers
docker compose logs -f

# View backend logs specifically
docker compose logs -f backend

# View postgres logs specifically
docker compose logs -f postgres

# View frontend logs specifically
docker compose logs -f frontend
```

---

## 7. Troubleshooting Guide

### Port 8000 or 5173 Already in Use
If port 8000 or 5173 is occupied by a local process outside Docker, stop local Uvicorn/Node dev servers:
```bash
# Windows PowerShell
Stop-Process -Id (Get-NetTCPConnection -LocalPort 8000).OwningProcess -Force
Stop-Process -Id (Get-NetTCPConnection -LocalPort 5173).OwningProcess -Force
```

### Backend Connection Failures
Verify the backend environment variable `DATABASE_URL` uses the Docker service name (`postgres`) rather than `localhost`:
```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@postgres:5432/churn_engine
```

### Frontend 404 Errors on Sub-Routes
Ensure `frontend/nginx.conf` contains the SPA fallback rule:
```nginx
location / {
    try_files $uri $uri/ /index.html;
}
```
