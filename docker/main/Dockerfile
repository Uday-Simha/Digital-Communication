FROM python:3.13-slim

# Set working directory
WORKDIR /app

# Install dependencies (use requirements.txt)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY messageengine/consumer/ ./consumer/
COPY common/ ./common/
COPY models/ ./models/
COPY messageengine/producer/ ./producer/
COPY messageengine/webhook/ ./webhook/
COPY main.py .
COPY .env .
COPY database/ ./database/
# Command to run the worker (ensure the script is executable)
CMD ["python", "main.py"]