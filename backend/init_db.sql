-- 1. API_Provider (Exchanges)
CREATE TABLE IF NOT EXISTS API_Provider (
    provider_id INTEGER PRIMARY KEY AUTOINCREMENT,
    provider_name VARCHAR(100) NOT NULL UNIQUE,
    api_url VARCHAR(255) NOT NULL,
    provider_type VARCHAR(50) DEFAULT 'api',
    status VARCHAR(50) DEFAULT 'active'
);

-- 2. Market_Pair (Token Pairs)
CREATE TABLE IF NOT EXISTS Market_Pair (
    pair_id INTEGER PRIMARY KEY AUTOINCREMENT,
    base_currency_code VARCHAR(20) NOT NULL,
    quote_currency_code VARCHAR(20) NOT NULL,
    pair_code VARCHAR(50) NOT NULL UNIQUE,
    is_active BOOLEAN DEFAULT 1,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 3. Exchange_Rate (Rate Snapshots)
CREATE TABLE IF NOT EXISTS Exchange_Rate (
    rate_id INTEGER PRIMARY KEY AUTOINCREMENT,
    pair_id INTEGER NOT NULL,
    provider_id INTEGER NOT NULL,
    rate DECIMAL(20, 10) NOT NULL,
    fetched_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (pair_id) REFERENCES Market_Pair(pair_id) ON DELETE CASCADE,
    FOREIGN KEY (provider_id) REFERENCES API_Provider(provider_id) ON DELETE CASCADE
);

-- 4. User
CREATE TABLE IF NOT EXISTS User (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT 1
);

-- 5. UserSession (Sessions)
CREATE TABLE IF NOT EXISTS UserSession (
    session_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    session_token VARCHAR(255) NOT NULL UNIQUE,
    login_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    logout_time DATETIME,
    ip_address VARCHAR(50),
    is_valid BOOLEAN DEFAULT 1,
    FOREIGN KEY (user_id) REFERENCES User(user_id) ON DELETE CASCADE
);

-- 6. Transaction (Swap Routing History)
CREATE TABLE IF NOT EXISTS "Transaction" (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    pair_id INTEGER NOT NULL,
    conversion_type VARCHAR(50) DEFAULT 'Indirect',
    requested_amount DECIMAL(20, 10) NOT NULL,
    result_amount DECIMAL(20, 10),
    transaction_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'computed',
    FOREIGN KEY (user_id) REFERENCES User(user_id) ON DELETE CASCADE,
    FOREIGN KEY (pair_id) REFERENCES Market_Pair(pair_id) ON DELETE CASCADE
);

-- 7. Transaction_Path (Hops computed for the transaction)
CREATE TABLE IF NOT EXISTS Transaction_Path (
    path_id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_id INTEGER NOT NULL,
    pair_id INTEGER NOT NULL,
    step_order INTEGER NOT NULL,
    step_rate DECIMAL(20, 10) NOT NULL,
    FOREIGN KEY (transaction_id) REFERENCES "Transaction"(transaction_id) ON DELETE CASCADE,
    FOREIGN KEY (pair_id) REFERENCES Market_Pair(pair_id) ON DELETE CASCADE
);

-- 8. Best_Rate (Max yield output for the swap)
CREATE TABLE IF NOT EXISTS Best_Rate (
    best_rate_id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_id INTEGER NOT NULL,
    final_rate DECIMAL(20, 10) NOT NULL,
    provider_id INTEGER,
    conversion_type VARCHAR(50) DEFAULT 'Indirect',
    calculated_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (transaction_id) REFERENCES "Transaction"(transaction_id) ON DELETE CASCADE,
    FOREIGN KEY (provider_id) REFERENCES API_Provider(provider_id) ON DELETE SET NULL
);

-- 9. API_Request_Log (Scraper Telemetry)
CREATE TABLE IF NOT EXISTS API_Request_Log (
    request_id INTEGER PRIMARY KEY AUTOINCREMENT,
    provider_id INTEGER NOT NULL,
    request_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    endpoint VARCHAR(255) NOT NULL,
    status VARCHAR(50) DEFAULT 'SUCCESS',
    response_time_ms DECIMAL(10, 2),
    FOREIGN KEY (provider_id) REFERENCES API_Provider(provider_id) ON DELETE CASCADE
);

-- 10. API_Error_Log (Scraper Errors)
CREATE TABLE IF NOT EXISTS API_Error_Log (
    error_id INTEGER PRIMARY KEY AUTOINCREMENT,
    provider_id INTEGER NOT NULL,
    request_id INTEGER,
    error_message TEXT NOT NULL,
    error_code VARCHAR(50),
    logged_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (provider_id) REFERENCES API_Provider(provider_id) ON DELETE CASCADE,
    FOREIGN KEY (request_id) REFERENCES API_Request_Log(request_id) ON DELETE SET NULL
);
