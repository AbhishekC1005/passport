#! /bin/bash

echo "START -- Tenancy Passport AI - CORE Bootstrap"

echo "STEP A: Copy other dependencies from S3"
bash /home/ec2-user/scripts/s3_fetch.sh

echo "STEP B: Get Secrets"
bash /home/ec2-user/scripts/get_secrets.sh

echo "STEP C: Run Install Scripts"
bash /home/ec2-user/scripts/install_dependencies.sh

echo "STEP D: Start CloudWatch Agent"
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl -a fetch-config -m ec2 -s -c file:/home/ec2-user/cw-config.json

echo "STEP E: Load SSL Certificates"
bash /home/ec2-user/scripts/load_ssl_certs.sh

echo "STEP F: Set Environment Variables"
export TP_ENV=PROD
echo "export TP_ENV=PROD" >> /home/ec2-user/.bash_profile
source /home/ec2-user/.bash_profile

echo "END -- Tenancy Passport AI - CORE Bootstrap"
