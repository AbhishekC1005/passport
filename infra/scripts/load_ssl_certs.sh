#!/bin/bash

cd /home/ec2-user

echo "Preparing SSL Certificates into JKS Keystore"
openssl pkcs12 -export -in /home/ec2-user/certs/cert.pem -inkey /home/ec2-user/certs/privkey.pem -out /home/ec2-user/certs/keystore.p12 -passout pass: -name tomcat -CAfile /home/ec2-user/certs/chain.pem

