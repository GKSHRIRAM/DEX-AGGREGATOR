# Currency Exchange Platform 💱

A high-performance, real-time Currency Exchange Platform that aggregates live exchange rates from multiple API providers and finds optimal conversion routes — both direct and indirect (multi-hop).

## Architecture

* **Frontend:** React + Vite with a modern glassmorphic UI
* **Backend:** FastAPI with asynchronous Python, SQLAlchemy 2.0 ORM
* **Database:** MySQL 8.0 with 10 normalized tables following a formal ER design
* **Rate Aggregation:** Scheduled fetching from multiple free/paid currency exchange APIs

## Features
- 💱 **Real-Time Rate Aggregation**: Fetches rates from ExchangeRate-API, FreeCurrencyAPI, and more
- 🔄 **Direct & Indirect Conversion**: Direct pair rates or multi-hop via intermediary currencies (USD, EUR, GBP)
- 📊 **Best Rate Detection**: Compares rates across providers to find the optimal conversion rate
- 📜 **Transaction History**: Full audit trail of all conversions with path details
- 🔐 **JWT Authentication**: Secure user sessions with IP/user-agent tracking
- 📋 **API Request Logging**: Full request/error logging for all provider API calls

## Database Schema (10 Tables)
1. `users` — User accounts
2. `market_pairs` — Currency pair definitions (USD/INR, EUR/USD, etc.)
3. `api_providers` — Exchange rate data sources
4. `transactions` — Conversion records
5. `transaction_paths` — Steps for indirect conversions
6. `best_rates` — Optimal rate per transaction
7. `exchange_rates` — Fetched rates from providers
8. `user_sessions` — Login session tracking
9. `api_request_logs` — Provider API call logs
10. `api_error_logs` — Provider API error details

For setup and installation, see [setup.md](setup.md).
