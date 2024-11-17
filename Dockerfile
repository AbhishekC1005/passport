# Use the latest Python slim image
FROM python:3.11-alpine

# Set the working directory in the container
WORKDIR /

# Create a virtual environment
RUN python3 -m venv /venv

# Activate the virtual environment and install dependencies
COPY /app/requirements.txt .
RUN . /venv/bin/activate && \
    python -m pip install --no-cache-dir --upgrade pip setuptools && \
    python -m pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code into the container
COPY /app/src .

# Make port 80 available to the world outside this container
EXPOSE 8000

# Define environment variable
ENV PYTHONUNBUFFERED=1

# Run the application using the virtual environment
CMD ["/bin/sh", "-c", ". /venv/bin/activate && python main.py"]

