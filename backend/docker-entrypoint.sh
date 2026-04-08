#!/bin/bash
set -e

echo "Waiting for PostgreSQL to start..."
while ! pg_isready -h database -U postgres; do
  sleep 1
done

echo "PostgreSQL is up - executing command"

# Run database setup/reset if needed
# You can uncomment this if you want it to reset every time, 
# but usually we just want it to initialize if empty.
# For a first-time user, let's run it to ensure tables exist.
python reset_db.py

# Start the Flask application
exec "$@"
