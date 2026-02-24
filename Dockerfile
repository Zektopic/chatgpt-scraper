# Dockerfile for ChatGPT Scraper API
FROM python:3.10-slim

# Install required packages
# Note: chromium-driver is present, but current main.py does not use it.
# If this project evolves into a real scraper, these dependencies will be used.
RUN apt-get update \
  && apt-get install -y --no-install-recommends \
  chromium-driver \
  && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port for FastAPI
EXPOSE 8000

# Define entrypoint to run FastAPI with Uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]