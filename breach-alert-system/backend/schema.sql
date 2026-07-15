-- Database Schema for Real-Time Data Breach Alert System
-- PostgreSQL 15 compatible

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Index on users.email for faster lookups
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- Monitored identifiers table
CREATE TABLE IF NOT EXISTS monitored_identifiers (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    identifier_hash VARCHAR(64) NOT NULL,
    identifier_type VARCHAR(20) NOT NULL CHECK (identifier_type IN ('email', 'phone', 'domain')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(identifier_hash, identifier_type)
);

-- Index on identifier_hash for fast breach checking
CREATE INDEX IF NOT EXISTS idx_monitored_identifiers_hash ON monitored_identifiers(identifier_hash);
-- Index on user_id for dashboard queries
CREATE INDEX IF NOT EXISTS idx_monitored_identifiers_user_id ON monitored_identifiers(user_id);
-- Index on created_at for time-based queries
CREATE INDEX IF NOT EXISTS idx_monitored_identifiers_created_at ON monitored_identifiers(created_at);

-- Breach alerts table
CREATE TABLE IF NOT EXISTS breach_alerts (
    id SERIAL PRIMARY KEY,
    identifier_hash VARCHAR(64) NOT NULL,
    breach_name VARCHAR(255) NOT NULL,
    data_classes TEXT[] NOT NULL,
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('Low', 'Medium', 'High', 'Critical')),
    detected_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    resolved BOOLEAN DEFAULT FALSE,
    resolved_at TIMESTAMP WITH TIME ZONE,
    source_type VARCHAR(20) DEFAULT 'public' CHECK (source_type IN ('public', 'forum', 'darkweb')),
    num_records_exposed INTEGER DEFAULT 0,
    mitigation_actions TEXT[] DEFAULT ARRAY[]::TEXT[]
);

-- Index on identifier_hash for alert lookups
CREATE INDEX IF NOT EXISTS idx_breach_alerts_hash ON breach_alerts(identifier_hash);
-- Index on detected_at for time-based queries and dashboard
CREATE INDEX IF NOT EXISTS idx_breach_alerts_detected_at ON breach_alerts(detected_at);
-- Index on resolved for filtering active alerts
CREATE INDEX IF NOT EXISTS idx_breach_alerts_resolved ON breach_alerts(resolved);
-- Index on severity for filtering by severity level
CREATE INDEX IF NOT EXISTS idx_breach_alerts_severity ON breach_alerts(severity);

-- Notifications sent table
CREATE TABLE IF NOT EXISTS notifications_sent (
    id SERIAL PRIMARY KEY,
    alert_id INTEGER REFERENCES breach_alerts(id) ON DELETE CASCADE,
    channel VARCHAR(20) NOT NULL CHECK (channel IN ('email', 'sms', 'push')),
    status VARCHAR(20) NOT NULL CHECK (status IN ('pending', 'sent', 'failed')),
    sent_at TIMESTAMP WITH TIME ZONE,
    error_msg TEXT,
    retry_count INTEGER DEFAULT 0
);

-- Index on alert_id for notification history
CREATE INDEX IF NOT EXISTS idx_notifications_alert_id ON notifications_sent(alert_id);
-- Index on status for filtering
CREATE INDEX IF NOT EXISTS idx_notifications_status ON notifications_sent(status);
-- Index on sent_at for time-based queries
CREATE INDEX IF NOT EXISTS idx_notifications_sent_at ON notifications_sent(sent_at);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to auto-update updated_at on users table
CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Insert sample user for testing (optional)
-- INSERT INTO users (email, phone) VALUES ('test@example.com', '+919876543210') ON CONFLICT (email) DO NOTHING;
