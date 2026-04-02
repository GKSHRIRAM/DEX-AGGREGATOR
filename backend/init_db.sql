-- ============================================================
-- SwapLens — MySQL 8.0 Database Initialisation Script
-- Run this ONCE before first app startup
-- ============================================================

CREATE DATABASE IF NOT EXISTS swaplens
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE swaplens;

-- ── exchanges ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS exchanges (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(100) NOT NULL UNIQUE,
    url             VARCHAR(255) NOT NULL,
    api_endpoint    VARCHAR(255),
    scrape_method   VARCHAR(50)  NOT NULL DEFAULT 'api',
    is_active       TINYINT(1)   NOT NULL DEFAULT 1,
    last_success_at DATETIME,
    last_error      TEXT,
    created_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── token_pairs ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS token_pairs (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    base_token    VARCHAR(20) NOT NULL,
    quote_token   VARCHAR(20) NOT NULL,
    base_address  VARCHAR(42),
    quote_address VARCHAR(42),
    created_at    DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_base_quote (base_token, quote_token)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── rate_snapshots (partitioned by day for time-series perf) ─
CREATE TABLE IF NOT EXISTS rate_snapshots (
    id          INT          NOT NULL AUTO_INCREMENT,
    exchange_id INT          NOT NULL,
    pair_id     INT          NOT NULL,
    rate        DECIMAL(30,10) NOT NULL,
    gas_fee     DECIMAL(20,8) NOT NULL DEFAULT 0,
    commission  DECIMAL(10,6) NOT NULL DEFAULT 0,
    slippage    DECIMAL(10,6) NOT NULL DEFAULT 0,
    captured_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_stale    TINYINT(1)   NOT NULL DEFAULT 0,
    PRIMARY KEY (id, captured_at),
    INDEX ix_rate_exchange_pair_time (exchange_id, pair_id, captured_at),
    INDEX ix_rate_pair_fresh         (pair_id, is_stale, captured_at)
)
ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
PARTITION BY RANGE (TO_DAYS(captured_at)) (
    PARTITION p_hist     VALUES LESS THAN (TO_DAYS('2026-04-01')),
    PARTITION p_20260401 VALUES LESS THAN (TO_DAYS('2026-04-02')),
    PARTITION p_20260402 VALUES LESS THAN (TO_DAYS('2026-04-03')),
    PARTITION p_20260403 VALUES LESS THAN (TO_DAYS('2026-04-04')),
    PARTITION p_20260404 VALUES LESS THAN (TO_DAYS('2026-04-05')),
    PARTITION p_20260405 VALUES LESS THAN (TO_DAYS('2026-04-06')),
    PARTITION p_20260406 VALUES LESS THAN (TO_DAYS('2026-04-07')),
    PARTITION p_20260407 VALUES LESS THAN (TO_DAYS('2026-04-08')),
    PARTITION p_20260408 VALUES LESS THAN (TO_DAYS('2026-04-09')),
    PARTITION p_20260409 VALUES LESS THAN (TO_DAYS('2026-04-10')),
    PARTITION p_20260410 VALUES LESS THAN (TO_DAYS('2026-04-11')),
    PARTITION p_20260411 VALUES LESS THAN (TO_DAYS('2026-04-12')),
    PARTITION p_20260412 VALUES LESS THAN (TO_DAYS('2026-04-13')),
    PARTITION p_20260413 VALUES LESS THAN (TO_DAYS('2026-04-14')),
    PARTITION p_20260414 VALUES LESS THAN (TO_DAYS('2026-04-15')),
    PARTITION p_20260415 VALUES LESS THAN (TO_DAYS('2026-04-16')),
    PARTITION p_20260416 VALUES LESS THAN (TO_DAYS('2026-04-17')),
    PARTITION p_20260417 VALUES LESS THAN (TO_DAYS('2026-04-18')),
    PARTITION p_20260418 VALUES LESS THAN (TO_DAYS('2026-04-19')),
    PARTITION p_20260419 VALUES LESS THAN (TO_DAYS('2026-04-20')),
    PARTITION p_20260420 VALUES LESS THAN (TO_DAYS('2026-04-21')),
    PARTITION p_20260421 VALUES LESS THAN (TO_DAYS('2026-04-22')),
    PARTITION p_20260422 VALUES LESS THAN (TO_DAYS('2026-04-23')),
    PARTITION p_20260423 VALUES LESS THAN (TO_DAYS('2026-04-24')),
    PARTITION p_20260424 VALUES LESS THAN (TO_DAYS('2026-04-25')),
    PARTITION p_20260425 VALUES LESS THAN (TO_DAYS('2026-04-26')),
    PARTITION p_20260426 VALUES LESS THAN (TO_DAYS('2026-04-27')),
    PARTITION p_20260427 VALUES LESS THAN (TO_DAYS('2026-04-28')),
    PARTITION p_20260428 VALUES LESS THAN (TO_DAYS('2026-04-29')),
    PARTITION p_20260429 VALUES LESS THAN (TO_DAYS('2026-04-30')),
    PARTITION p_20260430 VALUES LESS THAN (TO_DAYS('2026-05-01')),
    PARTITION p_future   VALUES LESS THAN MAXVALUE
);

-- ── users ────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    email         VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role          ENUM('user','admin') NOT NULL DEFAULT 'user',
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX ix_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── sessions ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS sessions (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT          NOT NULL,
    token      VARCHAR(512) NOT NULL UNIQUE,
    expires_at DATETIME     NOT NULL,
    created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX ix_session_token (token),
    INDEX ix_session_user  (user_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── search_history ───────────────────────────────────────────
CREATE TABLE IF NOT EXISTS search_history (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT            NOT NULL,
    pair_id         INT            NOT NULL,
    amount          DECIMAL(30,10) NOT NULL,
    best_route_json JSON,
    queried_at      DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX ix_history_user_time (user_id, queried_at),
    FOREIGN KEY (user_id) REFERENCES users(id)    ON DELETE CASCADE,
    FOREIGN KEY (pair_id) REFERENCES token_pairs(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── watchlists ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS watchlists (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT      NOT NULL,
    pair_id    INT      NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_watchlist_user_pair (user_id, pair_id),
    INDEX ix_watchlist_user (user_id),
    FOREIGN KEY (user_id) REFERENCES users(id)       ON DELETE CASCADE,
    FOREIGN KEY (pair_id) REFERENCES token_pairs(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ── Default admin user ───────────────────────────────────────
-- Password: Admin@123 (bcrypt hash — change in production!)
INSERT IGNORE INTO users (email, password_hash, role)
VALUES (
    'admin@swaplens.io',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMlJbekRShaEdr/V6j7j.WwrW.',
    'admin'
);

SELECT 'SwapLens database initialised successfully!' AS status;
