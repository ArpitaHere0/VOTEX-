# Use an official Python runtime as a parent image
FROM python:3.9-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Install system dependencies for OpenCV and Face Recognition
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    build-essential \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container at /app
COPY backend/requirements.txt /app/

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir --default-timeout=1000 -r requirements.txt

# Copy the backend files from the local directory to the container
COPY backend/ /app/backend/

# Copy the frontend files (templates and static)
COPY frontend/ /app/frontend/

# Set the working directory to the backend folder
WORKDIR /app/backend

# Make entrypoint script executable
RUN chmod +x docker-entrypoint.sh

# Expose port 5000 for the Flask app
EXPOSE 5000

# Set environment variables for DB (will be overridden by docker-compose)
ENV DATABASE_URL=postgresql://postgres:postgres@db:5432/VOTEX

# Use entrypoint script to wait for DB
ENTRYPOINT ["./docker-entrypoint.sh"]

# Run the application
CMD ["python", "app.py"]
