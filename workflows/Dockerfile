FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy workflow requirements
COPY workflows/requirements.txt ./workflows/requirements.txt
# Copy backend requirements for shared dependencies
COPY backend/requirements.txt ./backend/requirements.txt

# Install all requirements
RUN pip install --no-cache-dir -r workflows/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

# Copy backend code (for shared models and services)
COPY backend/ ./backend/
# Copy workflow code
COPY workflows/ ./workflows/

# Set environment variables
ENV PYTHONPATH=/app:/app/backend
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Create non-root user
RUN useradd --create-home --shell /bin/bash worker
RUN chown -R worker:worker /app
USER worker

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=10s --retries=3 \
  CMD python -c "print('Worker healthy')" || exit 1

# Default command - run from workflows directory
WORKDIR /app/workflows
CMD ["python", "worker.py"]