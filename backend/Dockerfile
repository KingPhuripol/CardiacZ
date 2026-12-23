FROM python:3.11-slim

WORKDIR /app

# Install system dependencies including FFmpeg, FLAC, curl, and build tools
RUN apt-get update && apt-get install -y \
    ffmpeg \
    flac \
    curl \
    gcc \
    g++ \
    make \
    python3-dev \
    && rm -rf /var/lib/apt/lists/*

# Create temp audio directory for CardiacZ-Talk
RUN mkdir -p /app/temp_audio && chmod 755 /app/temp_audio

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Set environment variables
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Add labels
LABEL cardiacz.service="backend" \
      cardiacz.version="1.0.0"

# Production command (use --reload only in development)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]