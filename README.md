# Data Leakage Detection & Prevention System

## Overview
This industry-standard system detects potential data leakage in Machine Learning datasets before they enter the training pipeline. It features a **FastAPI** backend with a 4-layer detection engine and a **Next.js** frontend with a premium "Aegis" design for governance.

## Project Structure
- `backend/`: Core ML Engine (FastAPI, SQLAlchemy, Scikit-Learn)
- `frontend/`: Dashboard & Reporting (Next.js, Tailwind CSS)
- `data/`: Local storage for Raw, Clean, and Artifacts

## Setup Instructions

### 1. Backend (ML Engine)
```bash
cd backend
# Install dependencies
pip install -r requirements.txt
# Initialize Database (SQLite/Postgres)
python init_db.py
# Start the Server
python main.py
```
> The API will run at `http://localhost:8000`. Swagger Docs available at `http://localhost:8000/docs`.

### 2. Frontend (Dashboard)
```bash
cd frontend
# Install dependencies
npm install
# Start Development Server
npm run dev
```
> Access the Dashboard at `http://localhost:3000`.

## Features Implemented
- **Leakage Detection**: Correlation, Temporal, Proxy, and Anomaly checks.
- **Workflow Automation**: Automatically blocks 'leaky' datasets and logs alerts.
- **Feature Engineering**: Automated imputation, scaling, and encoding.
- **Governance**: Comprehensive Audit Logs and Policy Management UI.
- **Security**: JWT Authentication and Admin-only modules.
