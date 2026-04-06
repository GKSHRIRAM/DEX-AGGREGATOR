# Currency Exchange Platform — Setup Instructions

This guide walks you through launching the entire stack locally.

## Prerequisites
- Node.js (v18+)
- Python (v3.9 or higher)
- MySQL Server 8.0+

## 1. Database Initialization
1. Start your MySQL server.
2. Run the schema initialization script:
```bash
mysql -u root -p < backend/init_db.sql
```
This creates the `currency_exchange` database with all 10 tables and seed data.

## 2. Backend Setup
1. Navigate to the `backend` directory.
2. Create a Python virtual environment:
```bash
cd backend
python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate
# Mac/Linux:
source venv/bin/activate
```
3. Install dependencies:
```bash
pip install -r requirements.txt
```
4. Configure `.env`:
   - Copy `.env.example` to `.env` if not already present
   - Set `DB_PASSWORD` to your MySQL root password
   - Optionally set API keys for currency exchange providers
5. Start the backend:
```bash
uvicorn main:app --reload
```
API docs available at `http://localhost:8000/docs`.

## 3. Frontend Setup
1. Open a new terminal and navigate to `frontend`:
```bash
cd frontend
npm install
npm run dev
```
2. Open `http://localhost:5173` in your browser.

## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Create account |
| POST | `/api/auth/login` | Login |
| GET | `/api/auth/me` | Current user |
| POST | `/api/convert/` | Convert currency |
| GET | `/api/rates/{pair_code}` | Rates for pair |
| GET | `/api/rates/all/latest` | All latest rates |
| GET | `/api/rates/history/{pair_code}` | Rate history |
| GET | `/api/transactions/` | User transaction history |
| GET | `/api/providers/` | List API providers |
| GET | `/api/providers/pairs` | List market pairs |
| GET | `/api/admin/stats` | Platform statistics |
| GET | `/api/health` | Health check |
