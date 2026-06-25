-- LocalBiz AI Toolkit - Supabase Schema
-- Run this in Supabase SQL Editor

-- 1. Usage Log (track daily usage per fingerprint)
CREATE TABLE IF NOT EXISTS usage_log (
    id BIGSERIAL PRIMARY KEY,
    fingerprint TEXT NOT NULL,
    tool_type TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_usage_log_fingerprint ON usage_log(fingerprint);
CREATE INDEX IF NOT EXISTS idx_usage_log_created_at ON usage_log(created_at);

-- 2. Activation Codes
CREATE TABLE IF NOT EXISTS activation_codes (
    id BIGSERIAL PRIMARY KEY,
    code TEXT UNIQUE NOT NULL,
    is_used BOOLEAN DEFAULT FALSE,
    used_by_fingerprint TEXT,
    used_at TIMESTAMPTZ,
    claimed_at TIMESTAMPTZ,
    claimed_by_fingerprint TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_activation_codes_code ON activation_codes(code);
CREATE INDEX IF NOT EXISTS idx_activation_codes_is_used ON activation_codes(is_used);

-- 3. Activated Users
CREATE TABLE IF NOT EXISTS activated_users (
    id BIGSERIAL PRIMARY KEY,
    fingerprint TEXT UNIQUE NOT NULL,
    activated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_activated_users_fingerprint ON activated_users(fingerprint);

-- 4. Settings (key-value store)
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
);

-- Enable Row Level Security (optional, for production)
-- ALTER TABLE usage_log ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE activation_codes ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE activated_users ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE settings ENABLE ROW LEVEL SECURITY;
