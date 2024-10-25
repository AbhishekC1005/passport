#!/bin/bash

cd /home/ec2-user

sudo yum update -y

sudo yum install -y python311
sudo ln -sf /usr/bin/python3.11 /usr/bin/python
sudo yum install -y amazon-cloudwatch-agent

python -m ensurepip --upgrade
sudo ln -sf ~/.local/bin/pip3 /usr/bin/pip

cd /home/ec2-user/app
python -m venv .

source bin/activate

pip install --upgrade pip setuptools

pip install -r requirements.txt
