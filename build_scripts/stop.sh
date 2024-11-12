#! /bin/bash

echo "Stopping AI Python application on port 8000..."

cd /home/ec2-user

 # Find the process ID (PID) of the application running on port 8080
PID=$(lsof -t -i:8000)

echo "PID: $PID"

# Check if a process was found
if [ -n "$PID" ]; then
    echo "Found process with PID: $PID. Sending SIGTERM..."
    kill $PID

    # Wait for up to 10 seconds for the process to terminate
    for i in {1..10}; do
        if ! kill -0 $PID 2>/dev/null; then
            echo "Process terminated gracefully."
            exit 0
        fi
        sleep 1
    done

    echo "Process did not terminate gracefully. Sending SIGKILL..."
    kill -9 $PID
    echo "Process forcefully terminated."
else
    echo "No process found running on port 8080."
fi

echo "Java application stopped."
