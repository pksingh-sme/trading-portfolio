# Use Python 3.11 slim image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements first to leverage Docker cache
COPY requirements.txt .

# Install system dependencies and Python packages
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port for Streamlit dashboard
EXPOSE 8501

# Create non-root user
RUN useradd --create-home --shell /bin/bash trader \
    && chown -R trader:trader /app
USER trader

# Default command to run the application
CMD ["python", "main.py"]