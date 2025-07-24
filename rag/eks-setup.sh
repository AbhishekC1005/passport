#!/bin/bash

set -e

export VPC_CIDR="10.0.0.0/16"
export PUBLIC_SUBNET_CIDR="10.0.1.0/24"
export PRIVATE_SUBNET_1_CIDR="10.0.2.0/24"
export PRIVATE_SUBNET_2_CIDR="10.0.3.0/24"
export REGION="us-east-1"
export CLUSTER_NAME="my-eks-cluster"

export ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)

create_resources() {
    echo "Creating VPC and EKS infrastructure..."

    echo "Creating VPC..."
    export VPC_ID=$(aws ec2 create-vpc \
        --cidr-block $VPC_CIDR \
        --tag-specifications ResourceType=vpc,Tags='[{Key=Name,Value=eks-vpc}]' \
        --query 'Vpc.VpcId' --output text)

    echo "VPC created: $VPC_ID"

    echo "Creating Internet Gateway..."
    export IGW_ID=$(aws ec2 create-internet-gateway \
        --tag-specifications ResourceType=internet-gateway,Tags='[{Key=Name,Value=eks-igw}]' \
        --query 'InternetGateway.InternetGatewayId' --output text)

    aws ec2 attach-internet-gateway --vpc-id $VPC_ID --internet-gateway-id $IGW_ID
    echo "Internet Gateway created and attached: $IGW_ID"

    echo "Creating public subnet..."
    export PUBLIC_SUBNET_ID=$(aws ec2 create-subnet \
        --vpc-id $VPC_ID \
        --cidr-block $PUBLIC_SUBNET_CIDR \
        --availability-zone ${REGION}a \
        --tag-specifications ResourceType=subnet,Tags='[{Key=Name,Value=eks-public}]' \
        --query 'Subnet.SubnetId' --output text)

    echo "Public subnet created: $PUBLIC_SUBNET_ID"

    echo "Creating private subnets..."
    export PRIVATE_SUBNET_1_ID=$(aws ec2 create-subnet \
        --vpc-id $VPC_ID \
        --cidr-block $PRIVATE_SUBNET_1_CIDR \
        --availability-zone ${REGION}a \
        --tag-specifications ResourceType=subnet,Tags='[{Key=Name,Value=eks-private-1}]' \
        --query 'Subnet.SubnetId' --output text)

    export PRIVATE_SUBNET_2_ID=$(aws ec2 create-subnet \
        --vpc-id $VPC_ID \
        --cidr-block $PRIVATE_SUBNET_2_CIDR \
        --availability-zone ${REGION}b \
        --tag-specifications ResourceType=subnet,Tags='[{Key=Name,Value=eks-private-2}]' \
        --query 'Subnet.SubnetId' --output text)

    echo "Private subnets created: $PRIVATE_SUBNET_1_ID, $PRIVATE_SUBNET_2_ID"

    echo "Creating route tables..."
    export PUBLIC_RT_ID=$(aws ec2 create-route-table \
        --vpc-id $VPC_ID \
        --tag-specifications ResourceType=route-table,Tags='[{Key=Name,Value=eks-public-rt}]' \
        --query 'RouteTable.RouteTableId' --output text)

    export PRIVATE_RT_ID=$(aws ec2 create-route-table \
        --vpc-id $VPC_ID \
        --tag-specifications ResourceType=route-table,Tags='[{Key=Name,Value=eks-private-rt}]' \
        --query 'RouteTable.RouteTableId' --output text)

    echo "Route tables created: $PUBLIC_RT_ID, $PRIVATE_RT_ID"

    echo "Configuring public route table..."
    aws ec2 create-route \
        --route-table-id $PUBLIC_RT_ID \
        --destination-cidr-block 0.0.0.0/0 \
        --gateway-id $IGW_ID

    aws ec2 modify-subnet-attribute \
        --subnet-id $PUBLIC_SUBNET_ID \
        --map-public-ip-on-launch

    aws ec2 associate-route-table \
        --subnet-id $PUBLIC_SUBNET_ID \
        --route-table-id $PUBLIC_RT_ID

    echo "Creating NAT Gateway..."
    export EIP_ID=$(aws ec2 allocate-address \
        --domain vpc \
        --query 'AllocationId' --output text)

    export NAT_GATEWAY_ID=$(aws ec2 create-nat-gateway \
        --subnet-id $PUBLIC_SUBNET_ID \
        --allocation-id $EIP_ID \
        --query 'NatGateway.NatGatewayId' --output text)

    aws ec2 create-tags \
        --resources $NAT_GATEWAY_ID \
        --tags Key=Name,Value=eks-nat

    echo "NAT Gateway created: $NAT_GATEWAY_ID"

    echo "Waiting for NAT Gateway to be available..."
    aws ec2 wait nat-gateway-available --nat-gateway-ids $NAT_GATEWAY_ID

    echo "Configuring private route table..."
    aws ec2 create-route \
        --route-table-id $PRIVATE_RT_ID \
        --destination-cidr-block 0.0.0.0/0 \
        --nat-gateway-id $NAT_GATEWAY_ID

    aws ec2 associate-route-table \
        --subnet-id $PRIVATE_SUBNET_1_ID \
        --route-table-id $PRIVATE_RT_ID

    aws ec2 associate-route-table \
        --subnet-id $PRIVATE_SUBNET_2_ID \
        --route-table-id $PRIVATE_RT_ID

    echo "Creating IAM role for EKS..."
    cat > trust-policy.json << EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "eks.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    }
  ]
}
EOF

    aws iam create-role \
        --role-name AmazonEKSClusterRole \
        --assume-role-policy-document file://trust-policy.json \
        --no-cli-pager 2>/dev/null || echo "IAM role already exists"

    aws iam attach-role-policy \
        --role-name AmazonEKSClusterRole \
        --policy-arn arn:aws:iam::aws:policy/AmazonEKSClusterPolicy \
        --no-cli-pager 2>/dev/null || echo "IAM policy already attached"

    echo "Creating security group for EKS..."
    export SECURITY_GROUP_ID=$(aws ec2 create-security-group \
        --group-name eks-cluster-sg \
        --description "Security group for EKS cluster" \
        --vpc-id $VPC_ID \
        --query 'GroupId' --output text)

    aws ec2 authorize-security-group-ingress \
        --group-id $SECURITY_GROUP_ID \
        --protocol tcp \
        --port 443 \
        --cidr 0.0.0.0/0 \
        --no-cli-pager 2>/dev/null || echo "Ingress rule already exists"

    aws ec2 authorize-security-group-egress \
        --group-id $SECURITY_GROUP_ID \
        --protocol -1 \
        --port -1 \
        --cidr 0.0.0.0/0 \
        --no-cli-pager 2>/dev/null || echo "Egress rule already exists"

    echo "Security group created: $SECURITY_GROUP_ID"

    echo "Creating EKS cluster..."
    aws eks create-cluster \
        --name $CLUSTER_NAME \
        --role-arn arn:aws:iam::${ACCOUNT_ID}:role/AmazonEKSClusterRole \
        --resources-vpc-config subnetIds=${PRIVATE_SUBNET_1_ID},${PRIVATE_SUBNET_2_ID},securityGroupIds=${SECURITY_GROUP_ID} \
        --region ${REGION} \
        --kubernetes-version 1.28

    echo "Waiting for EKS cluster to be active..."
    aws eks wait cluster-active \
        --name $CLUSTER_NAME \
        --region ${REGION}

    echo "EKS cluster created successfully!"
    echo "VPC ID: $VPC_ID"
    echo "Public Subnet: $PUBLIC_SUBNET_ID"
    echo "Private Subnet 1: $PRIVATE_SUBNET_1_ID"
    echo "Private Subnet 2: $PRIVATE_SUBNET_2_ID"
    echo "NAT Gateway: $NAT_GATEWAY_ID"
    echo "Security Group: $SECURITY_GROUP_ID"
    echo "EKS Cluster: $CLUSTER_NAME"

    cat > eks-variables.env << EOF
export VPC_ID="$VPC_ID"
export PUBLIC_SUBNET_ID="$PUBLIC_SUBNET_ID"
export PRIVATE_SUBNET_1_ID="$PRIVATE_SUBNET_1_ID"
export PRIVATE_SUBNET_2_ID="$PRIVATE_SUBNET_2_ID"
export IGW_ID="$IGW_ID"
export NAT_GATEWAY_ID="$NAT_GATEWAY_ID"
export EIP_ID="$EIP_ID"
export SECURITY_GROUP_ID="$SECURITY_GROUP_ID"
export CLUSTER_NAME="$CLUSTER_NAME"
export REGION="$REGION"
export ACCOUNT_ID="$ACCOUNT_ID"
EOF

    echo "Variables exported to: eks-variables.env"
    echo "To use variables in new terminal: source eks-variables.env"
}

delete_resources() {
    echo "Deleting EKS cluster..."
    aws eks delete-cluster --name $CLUSTER_NAME --region $REGION

    echo "Waiting for EKS cluster to be deleted..."
    aws eks wait cluster-deleted --name $CLUSTER_NAME --region $REGION

    echo "Deleting NAT Gateway..."
    aws ec2 delete-nat-gateway --nat-gateway-id $NAT_GATEWAY_ID

    echo "Waiting for NAT Gateway to be deleted..."
    aws ec2 wait nat-gateway-deleted --nat-gateway-ids $NAT_GATEWAY_ID

    echo "Releasing Elastic IP..."
    aws ec2 release-address --allocation-id $EIP_ID

    echo "Deleting security group..."
    aws ec2 delete-security-group --group-id $SECURITY_GROUP_ID

    echo "Deleting private subnets..."
    aws ec2 delete-subnet --subnet-id $PRIVATE_SUBNET_1_ID
    aws ec2 delete-subnet --subnet-id $PRIVATE_SUBNET_2_ID

    echo "Deleting public subnet..."
    aws ec2 delete-subnet --subnet-id $PUBLIC_SUBNET_ID

    echo "Deleting route tables..."
    aws ec2 delete-route-table --route-table-id $PRIVATE_RT_ID
    aws ec2 delete-route-table --route-table-id $PUBLIC_RT_ID

    echo "Detaching and deleting Internet Gateway..."
    aws ec2 detach-internet-gateway --vpc-id $VPC_ID --internet-gateway-id $IGW_ID
    aws ec2 delete-internet-gateway --internet-gateway-id $IGW_ID

    echo "Deleting VPC..."
    aws ec2 delete-vpc --vpc-id $VPC_ID

    echo "Deleting IAM role..."
    aws iam detach-role-policy --role-name AmazonEKSClusterRole --policy-arn arn:aws:iam::aws:policy/AmazonEKSClusterPolicy
    aws iam delete-role --role-name AmazonEKSClusterRole

    echo "Cleaning up files..."
    rm -f trust-policy.json eks-variables.env

    echo "All resources deleted successfully!"
}

case "$1" in
    "create")
        create_resources
        ;;
    "delete")
        if [ -f "eks-variables.env" ]; then
            source eks-variables.env
            delete_resources
        else
            echo "Error: eks-variables.env not found."
            echo "This could mean:"
            echo "1. You haven't run 'create' yet"
            echo "2. The create command failed"
            echo "3. The file was deleted"
            echo ""
            echo "To create resources: $0 create"
            echo "To manually delete resources, you'll need to provide the resource IDs"
            exit 1
        fi
        ;;
    "status")
        if [ -f "eks-variables.env" ]; then
            source eks-variables.env
            echo "Current EKS setup status:"
            echo "VPC ID: $VPC_ID"
            echo "Cluster: $CLUSTER_NAME"
            echo "Region: $REGION"
            echo ""
            echo "Checking cluster status..."
            aws eks describe-cluster --name $CLUSTER_NAME --region $REGION --query 'cluster.status' --output text
        else
            echo "No eks-variables.env found. Run 'create' first."
        fi
        ;;
    *)
        echo "Usage: $0 {create|delete|status}"
        echo "  create - Create VPC, subnets, and EKS cluster"
        echo "  delete - Delete all created resources"
        echo "  status - Check current setup status"
        exit 1
        ;;
esac 