# Aegis: Data Leakage Detection & Governance System

Aegis is a production-grade environment designed to detect and prevent data leakage in Machine Learning pipelines. It combines a high-performance FastAPI engine with a premium Next.js governance dashboard.

## Key Features

- **Multi-Layer Detection**: 4-engine validation (Correlation, Temporal, Proxy, and Statistical Anomaly).
- **Auto-Target Discovery**: Advanced scoring heuristic to automatically identify target variables.
- **Smart ML Pipeline**: Automatic task detection (Regression vs Classification) and training.
- **Governance Dashboard**: Full audit trails, policy management, and real-time alerts.
- **Secure Access**: JWT-based authentication with bcrypt hashing.

## Project Structure

- `/backend`: FastAPI service, ML engines, and SQL database logic.
- `/frontend`: Next.js 14 dashboard using Tailwind CSS and glassmorphism UI.
- `/data`: Local warehouse for raw data, clean datasets, and model artifacts.

## Quick Start

### Backend Installation
```bash
cd backend
pip install -r requirements.txt
python init_db.py
python main.py
```
*API: [http://localhost:8000](http://localhost:8000) | Docs: [/docs](http://localhost:8000/docs)*

### Frontend Installation
```bash
cd frontend
npm install
npm run dev
```
*Dashboard: [http://localhost:3000](http://localhost:3000)*

## Security Note
For development, local authentication is handled via JWT. The initial admin account is created during the database initialization step (`init_db.py`). 

> [!IMPORTANT]
> Change default passwords and use environment variables for sensitive secrets before deploying to a production environment.
