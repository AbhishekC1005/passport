#! /bin/bash

echo "Fetching Tenancy Passport AI from S3"

aws s3 cp s3://tenancy-passport-assets/certs/ /home/ec2-user/certs/ --recursive
aws s3 cp s3://tenancy-passport-assets/infra/cw-config.json /home/ec2-user/cw-config.json 
aws s3 cp s3://tenancy-passport-assets/ai/app /home/ec2-user/app/ --recursive
