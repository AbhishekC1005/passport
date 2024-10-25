#!/bin/bash

cd /home/ec2-user

sudo yum update -y

sudo yum install python311
sudo ln -sf /usr/bin/python3.11 /usr/bin/python
sudo yum install -y amazon-cloudwatch-agent
