# Start from a small official Python image matching your local version (3.10).
FROM python:3.10-slim

# Sensible Python defaults inside containers:
#   - don't write .pyc files
#   - don't buffer stdout/stderr, so logs appear immediately
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Everything happens inside /app in the container.
WORKDIR /app

# Copy your whole project in.
COPY . .

# Install your package + all declared dependencies (from pyproject.toml).
RUN pip install --upgrade pip && pip install .

# No CMD here on purpose — docker-compose gives each service its own command.
