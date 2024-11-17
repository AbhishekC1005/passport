#! /bin/bash

echo "Starting build"

cd /home/ec2-user

pwd

aws s3 cp s3://tenancy-passport-assets/scripts/get_secrets_python_ai.sh /home/ec2-user/scripts/get_secrets_python_ai.sh

pwd

chmod +x /home/ec2-user/scripts/get_secrets_python_ai.sh
/home/ec2-user/scripts/get_secrets_python_ai.sh

pwd

cd /home/ec2-user/ai/app/

echo "Activating virtual environment /home/ec2-user/ai/app/bin/activate"
source bin/activate

echo "Upgrading pip"
pip install --upgrade pip

echo "Installing requirements"
pip install -r requirements.txt

cd /home/ec2-user/ai/app/src/

source /home/ec2-user/.bashrc
echo "TP_ENV: $TP_ENV"

# Ensure the Python script exists before attempting to start it
if [ -f /home/ec2-user/ai/app/src/main.py ]; then
    echo "Starting Python application..."
    python /home/ec2-user/ai/app/src/main.py >> /home/ec2-user/ai/application.log 2>&1 &
    echo "Python application started successfully."
else
    echo "Error: main.py file not found!"
fi

echo "Build complete"
