#!/bin/bash
sudo su
# Variables
AWS_REGION="eu-west-2"
ECR_REPOSITORY="339712985317.dkr.ecr.eu-west-2.amazonaws.com/tp-ai:latest"

# Get the ECR login command and execute it
aws ecr get-login-password --region $AWS_REGION | sudo docker login --username AWS --password-stdin 339712985317.dkr.ecr.eu-west-2.amazonaws.com

# Pull the Docker image from ECR
sudo docker pull $ECR_REPOSITORY

# Run the Docker image
sudo docker run -d $ECR_REPOSITORY

docker exec -it $(docker ps -q --filter ancestor=339712985317.dkr.ecr.eu-west-2.amazonaws.com/tp-ai:latest) /bin/sh

docker stop $(docker ps -q --filter ancestor=339712985317.dkr.ecr.eu-west-2.amazonaws.com/tp-ai:latest)
