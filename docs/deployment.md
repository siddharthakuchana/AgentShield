

\# AgentShield Deployment



\## Current Deployment



AgentShield uses Docker Compose to run PostgreSQL.



The FastAPI backend and React frontend run locally during development.



\## Services



| Component | Technology | Deployment |

|---|---|---|

| Frontend | React + Vite | Local development server |

| Backend | FastAPI | Local Uvicorn server |

| Database | PostgreSQL 17 | Docker container |



\## Start PostgreSQL



From the project root:



```powershell

docker compose -f .\\infrastructure\\docker-compose.yml up -d

```



Check container health:



```powershell

docker compose -f .\\infrastructure\\docker-compose.yml ps

```



\## Start the Backend



```powershell

cd .\\backend



.\\.venv\\Scripts\\Activate.ps1



uvicorn app.main:app --reload

```



Backend API documentation:



http://localhost:8000/docs



\## Start the Frontend



In a separate terminal:



```powershell

cd .\\frontend



npm run dev

```



Open the local URL provided by Vite.



\## Stop PostgreSQL



From the project root:



```powershell

docker compose -f .\\infrastructure\\docker-compose.yml down

```



The named PostgreSQL volume is retained when `down` is used without `-v`.



\## Current Limitations



\- Only PostgreSQL is containerized.

\- Backend and frontend are not yet deployed as containers.

\- Audit events and approval requests are currently stored in memory.

\- The database password is a development configuration and must be moved to environment variables or secrets before production deployment.

\- The application is a security framework prototype and requires additional hardening before production use.



