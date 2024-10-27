#!/bin/bash

exec > >(tee /var/log/user-data.log | logger -t user-data -s 2>/dev/console) 2>&1

echo "STEP 1: Copy Install Scripts from S3"
aws s3 cp s3://tenancy-passport-assets/ai/scripts/ /home/ec2-user/scripts/ --recursive
chmod +x /home/ec2-user/scripts/*

echo "STEP 2: Run Core Bootstrap"
bash /home/ec2-user/scripts/core_bootstrap.sh

echo "STEP 3: Start Tenancy Passport AI Service"
source /home/ec2-user/app/bin/activate
cd /home/ec2-user/app/src
source /home/ec2-user/.bashrc
echo "TP_ENV: $TP_ENV"

source /home/ec2-user/app/bin/activate
python main.py >> /home/ec2-user/application.log 2>&1  &
