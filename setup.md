# SwapLens Setup Instructions

This guide will walk you through launching the entire stack locally for development or production use.

## Prerequisites
- Node.js (v18+)
- Python (v3.9 or higher)
- MySQL Server 8.0+

## 1. Database Initialization
You must have a MySQL server running to ingest data globally.
1. Open up your MySQL client or CLI tool.
2. Initialize the database schema and populate the dummy exchange configuration by running the provided SQL script:
```bash
# In your terminal
mysql -u root -p < backend/init_db.sql
```

## 2. Backend Setup
The backend runs entirely off FastAPI.
1. Navigate into the `backend` directory.
2. Create and connect to an isolated Python execution environment.
```bash
cd backend
python -m venv venv
# On Windows PowerShell:
.\venv\Scripts\Activate
# On Mac/Linux:
source venv/bin/activate
```
3. Install dependencies:
```bash
pip install -r requirements.txt
pip install greenlet
```
4. Configure `.env`:
Create `.env` inside `/backend` according to `.env` parameters if they are not already populated. Standard variables map `DB_PASSWORD` to your local SQL root credentials.
5. Start Uvicorn background server:
```bash
uvicorn main:app --reload
```

## 3. Frontend Setup
The frontend uses Vite mapped securely to the backend engine.
1. Open a new terminal tab and navigate to `frontend`.
```bash
cd frontend
```
2. Build local modules:
```bash
npm install
```
3. Launch proxy server:
```bash
npm run dev
```

Navigate to `http://localhost:5173`. If you encounter unauthorized API requests remotely over tunneling, adjust your global proxy configurations inside `vite.config.js` properly!
