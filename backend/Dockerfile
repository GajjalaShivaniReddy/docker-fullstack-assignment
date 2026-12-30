# Lightweight official Python base image
FROM python:3.12-slim

# Set working directory inside the container
WORKDIR /app

# Install Python dependencies first to leverage Docker layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source code
COPY app.py .

# Ensure data directory exists for persisted JSON submissions
RUN mkdir -p /app/data

# Environment variables
ENV PYTHONUNBUFFERED=1
ENV PORT=5000

# Expose Flask port
EXPOSE 5000

# Start the Flask server
CMD ["python", "app.py"]
