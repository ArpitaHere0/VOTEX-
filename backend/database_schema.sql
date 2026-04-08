-- Drop existing tables if they exist to start fresh
DROP TABLE IF EXISTS authentication_logs CASCADE;
DROP TABLE IF EXISTS face_embeddings CASCADE;
DROP TABLE IF EXISTS parties CASCADE;
DROP TABLE IF EXISTS votes CASCADE;
DROP TABLE IF EXISTS users CASCADE;
DROP TABLE IF EXISTS system_settings CASCADE;

-- 1. Users Table (Combined voter and admin info)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(150) NOT NULL,
    voter_id VARCHAR(50) UNIQUE NOT NULL,
    role VARCHAR(20) DEFAULT 'user', -- 'admin' or 'user'
    username VARCHAR(50) UNIQUE, -- Only needed for admins
    password_hash TEXT, -- Only needed for admins
    age INTEGER,
    gender VARCHAR(20),
    has_voted BOOLEAN DEFAULT FALSE,
    voted_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. System Settings Table (For global application state)
CREATE TABLE system_settings (
    key VARCHAR(50) PRIMARY KEY,
    value TEXT NOT NULL
);

-- 3. Face Embeddings Table
CREATE TABLE face_embeddings (
    id SERIAL PRIMARY KEY,
    voter_id VARCHAR(50) NOT NULL REFERENCES users(voter_id) ON DELETE CASCADE,
    embedding DOUBLE PRECISION[] NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. Parties Table (Candidates)
CREATE TABLE parties (
    party_id SERIAL PRIMARY KEY,
    party_name VARCHAR(100) NOT NULL,
    candidate_name VARCHAR(100) NOT NULL
);

-- 5. Votes Table (To store the actual cast vote)
CREATE TABLE votes (
    vote_id SERIAL PRIMARY KEY,
    voter_id VARCHAR(50) NOT NULL UNIQUE REFERENCES users(voter_id) ON DELETE CASCADE,
    party_id INTEGER NOT NULL REFERENCES parties(party_id),
    casted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 6. Authentication Logs Table (Audit trail)
CREATE TABLE authentication_logs (
    id SERIAL PRIMARY KEY,
    voter_id VARCHAR(50),
    attempt_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20), -- 'success', 'denied', 'fraudulent'
    distance DOUBLE PRECISION,
    remarks TEXT
);

-- INITIAL SEED DATA
-- Insert sample candidates
INSERT INTO parties (party_name, candidate_name) VALUES 
('Progressive Alliance', 'Jane Doe'),
('National Green Party', 'John Smith'),
('Urban Development Coalition', 'Robert Johnson'),
('NOTA', 'None of the above');

-- Insert default Admin (Password is 'admin123' hashed - placeholder for setup)
-- In production, the backend will set this properly.
INSERT INTO users (full_name, voter_id, role, username, password_hash) VALUES
('System Administrator', 'ADMIN001', 'admin', 'admin', '$2b$12$K7v1Y8M8f.kEqH4uG7xH.uO8L6mGzX8Hq4Y9z8n7v6r5t4e3w2q1'); 

-- Initialize global voting state
INSERT INTO system_settings (key, value) VALUES ('voting_enabled', 'true');