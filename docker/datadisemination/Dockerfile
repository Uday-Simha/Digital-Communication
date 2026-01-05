FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install dependencies (use requirements.txt)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Command to run the worker (ensure the script is executable)
CMD ["python", "messageengine/consumer/triggerstatus/datadesimination.py"]