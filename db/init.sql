-- Initialize PostgreSQL database for events ingestion
-- This script is automatically executed when the database container starts

-- Create events table
CREATE TABLE IF NOT EXISTS events (
  id SERIAL PRIMARY KEY,
  source VARCHAR(100) NOT NULL,
  event_type VARCHAR(100) NOT NULL,
  payload JSONB,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create index on created_at for efficient sorting
CREATE INDEX IF NOT EXISTS idx_events_created_at ON events (created_at DESC);

-- Create index on source for filtering
CREATE INDEX IF NOT EXISTS idx_events_source ON events (source);

-- Create index on event_type for filtering
CREATE INDEX IF NOT EXISTS idx_events_event_type ON events (event_type);

-- Log table creation
\echo 'Events table created successfully'
