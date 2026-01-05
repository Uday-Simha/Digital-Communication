FROM python:3.12-slim
# Expose the application and Redis ports
EXPOSE 8008
# EXPOSE 6379
 
# Keeps Python from generating .pyc files in the container
# ENV PYTHONDONTWRITEBYTECODE=1
 
# Turns off buffering for easier container logging
# ENV PYTHONUNBUFFERED=1
 
# Install pip requirements
COPY requirements.txt .
RUN python -m pip install -r requirements.txt
RUN pip install twilio 
RUN pip install PyJWT==1.7.1
 
# Set the working directory
WORKDIR /app
COPY . /app

# COPY . .
 
# Creates a non-root user with an explicit UID and adds permission to access the /app folder
RUN adduser -u 5678 --disabled-password --gecos "" appuser && chown -R appuser /app
 
# Start Redis and your application
CMD su appuser -c "uvicorn main:app --host 0.0.0.0 --port 8008"

 