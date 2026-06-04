-- =====================================================================
-- DATABASE SCHEMA & SAMPLE DATA SEED SCRIPT
-- Project: Currency Pulse Desktop Dashboard
-- Database Type: SQLite / Standard SQL
-- =====================================================================

-- ── 1. TABLE INITIALIZATION (DDL) ────────────────────────────────────

-- Table: cached_rates (Stores latest synced values)
CREATE TABLE IF NOT EXISTS cached_rates (
    currency TEXT PRIMARY KEY,
    rate REAL NOT NULL,
    last_updated TEXT NOT NULL
);

-- Table: conversion_history (Stores conversion transaction logs)
CREATE TABLE IF NOT EXISTS conversion_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_currency TEXT NOT NULL,
    to_currency TEXT NOT NULL,
    from_amount REAL NOT NULL,
    to_amount REAL NOT NULL,
    rate REAL NOT NULL,
    timestamp TEXT NOT NULL
);

-- Table: rate_alerts (Stores registered rate threshold notifications)
CREATE TABLE IF NOT EXISTS rate_alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_currency TEXT NOT NULL,
    to_currency TEXT NOT NULL,
    target_rate REAL NOT NULL,
    condition_type TEXT NOT NULL, -- 'ABOVE' or 'BELOW'
    is_active INTEGER DEFAULT 1
);

-- Table: historical_rates (Stores 30-day rates to build analytics charts)
CREATE TABLE IF NOT EXISTS historical_rates (
    date_str TEXT NOT NULL,
    from_currency TEXT NOT NULL,
    to_currency TEXT NOT NULL,
    rate REAL NOT NULL,
    PRIMARY KEY (date_str, from_currency, to_currency)
);


-- ── 2. SAMPLE DATA SEEDING (DML) ─────────────────────────────────────

-- Seed cached_rates with default fallback rates
INSERT OR REPLACE INTO cached_rates (currency, rate, last_updated) VALUES 
('USD', 1.0, datetime('now')),
('EUR', 0.92, datetime('now')),
('GBP', 0.79, datetime('now')),
('PKR', 278.50, datetime('now')),
('INR', 83.35, datetime('now')),
('CAD', 1.37, datetime('now')),
('AUD', 1.51, datetime('now')),
('JPY', 156.40, datetime('now')),
('CNY', 7.24, datetime('now')),
('AED', 3.67, datetime('now')),
('SAR', 3.75, datetime('now')),
('CHF', 0.90, datetime('now')),
('NZD', 1.63, datetime('now')),
('SGD', 1.35, datetime('now')),
('HKD', 7.82, datetime('now')),
('ZAR', 18.80, datetime('now')),
('TRY', 32.20, datetime('now')),
('KRW', 1375.0, datetime('now')),
('BRL', 5.15, datetime('now')),
('MXN', 16.70, datetime('now'));

-- Seed historical USD to major currency pairs for line charting (Past 3 Days Sample)
INSERT OR IGNORE INTO historical_rates (date_str, from_currency, to_currency, rate) VALUES
-- USD Base Conversions
('2026-06-01', 'USD', 'EUR', 0.921),
('2026-06-01', 'USD', 'PKR', 278.4),
('2026-06-01', 'USD', 'INR', 83.31),
('2026-06-02', 'USD', 'EUR', 0.920),
('2026-06-02', 'USD', 'PKR', 278.5),
('2026-06-02', 'USD', 'INR', 83.35),
('2026-06-03', 'USD', 'EUR', 0.922),
('2026-06-03', 'USD', 'PKR', 278.6),
('2026-06-03', 'USD', 'INR', 83.39),
-- Reverse Conversions (Target to USD Base)
('2026-06-01', 'EUR', 'USD', 1.0857),
('2026-06-01', 'PKR', 'USD', 0.00359),
('2026-06-01', 'INR', 'USD', 0.012),
('2026-06-02', 'EUR', 'USD', 1.0869),
('2026-06-02', 'PKR', 'USD', 0.00359),
('2026-06-02', 'INR', 'USD', 0.012),
('2026-06-03', 'EUR', 'USD', 1.0845),
('2026-06-03', 'PKR', 'USD', 0.00358),
('2026-06-03', 'INR', 'USD', 0.01199);

-- Seed some template rate alarm alerts
INSERT INTO rate_alerts (from_currency, to_currency, target_rate, condition_type, is_active) VALUES
('USD', 'PKR', 280.00, 'ABOVE', 1),
('EUR', 'USD', 1.10, 'ABOVE', 1),
('GBP', 'EUR', 1.15, 'BELOW', 1);

-- Seed template conversion logs
INSERT INTO conversion_history (from_currency, to_currency, from_amount, to_amount, rate, timestamp) VALUES
('USD', 'EUR', 100.0, 92.0, 0.92, '2026-06-02 11:20:00'),
('USD', 'PKR', 50.0, 13925.0, 278.50, '2026-06-02 11:45:00'),
('EUR', 'INR', 10.0, 905.9, 90.59, '2026-06-02 12:05:00');

-- =====================================================================
-- SELECT / VERIFICATION TEMPLATES
-- =====================================================================
-- Fetch conversion history: SELECT * FROM conversion_history ORDER BY id DESC;
-- Fetch active rate alerts: SELECT * FROM rate_alerts WHERE is_active = 1;
-- Fetch USD to EUR rates: SELECT * FROM historical_rates WHERE from_currency = 'USD' AND to_currency = 'EUR';
