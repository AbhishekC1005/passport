#!/bin/bash

# Set the current directory to /home/ec2-user
cd /home/ec2-user/app/src/config

# Define the output file
OUTPUT_FILE="vaulted.toml"

# Clear the output file if it exists
> $OUTPUT_FILE

# Get the list of parameter names that start with "tp-"
PARAMETER_NAMES=$(aws ssm describe-parameters --parameter-filters "Key=Name,Option=BeginsWith,Values=tp-" --region "eu-west-2" --query "Parameters[*].Name" --output text)

# Loop through each parameter name
for PARAM_NAME in $PARAMETER_NAMES; do
    # Get the parameter value, decrypting it
    PARAM_VALUE=$(aws ssm get-parameter --name "$PARAM_NAME" --with-decryption --region "eu-west-2" --query "Parameter.Value" --output text)
    
    # Append the parameter in the format key = "value" to the output file
    echo "$PARAM_NAME = \"$PARAM_VALUE\"" >> $OUTPUT_FILE
done

echo "Parameters have been saved to $OUTPUT_FILE"
