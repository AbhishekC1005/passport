# Use the latest Python slim image
FROM python:3.11-alpine

# Set the working directory in the container
WORKDIR /app


# Create a virtual environment
RUN python3 -m venv /app

# Activate the virtual environment and install dependencies
COPY requirements.txt /app/requirements.txt
RUN . /app/bin/activate && \
    python -m pip install --no-cache-dir --upgrade pip setuptools && \
    python -m pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code into the container
COPY /src /app/src

# Make port 80 available to the world outside this container
EXPOSE 8000

ENV TP_ENV=PROD

RUN echo "TP_ENV: $TP_ENV"

# Define environment variable
ENV PYTHONUNBUFFERED=1

WORKDIR /app/src

# Run the application using the virtual environment
CMD ["/bin/sh", "-c", ". /app/bin/activate && python main.py"]

