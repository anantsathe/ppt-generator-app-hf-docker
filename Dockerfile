# Start from a lightweight Python base image
FROM python:3.10-slim

# Install system dependencies needed by python-pptx (lxml requires libxml2 & libxslt)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libxml2-dev \
    libxslt-dev \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy code
COPY app.py .

# Hugging Face Spaces expects app to run on port 7860
EXPOSE 7860

# Set environment variable for Anthropic API key (user can set in HF Secrets)
ENV ANTHROPIC_API_KEY=""

# Run the app
CMD ["python", "app.py"]
