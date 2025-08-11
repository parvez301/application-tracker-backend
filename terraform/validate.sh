#!/bin/bash

# Terraform Local Testing and Validation Script
# Usage: ./validate.sh [environment]

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default environment
ENVIRONMENT=${1:-"staging"}
TFVARS_FILE="${ENVIRONMENT}.tfvars"

echo -e "${BLUE}🚀 Terraform Validation Script${NC}"
echo -e "${BLUE}Environment: ${ENVIRONMENT}${NC}"
echo ""

# Check if Terraform is installed
if ! command -v terraform &> /dev/null; then
    echo -e "${RED}❌ Terraform is not installed. Please install it first.${NC}"
    echo "   macOS: brew install terraform"
    echo "   Other: https://learn.hashicorp.com/tutorials/terraform/install-cli"
    exit 1
fi

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo -e "${RED}❌ AWS CLI is not installed. Please install it first.${NC}"
    echo "   macOS: brew install awscli"
    exit 1
fi

echo -e "${GREEN}✅ Prerequisites check passed${NC}"
echo ""

# Check AWS credentials
echo -e "${YELLOW}🔑 Checking AWS credentials...${NC}"
if aws sts get-caller-identity &> /dev/null; then
    ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
    USER_ARN=$(aws sts get-caller-identity --query Arn --output text)
    echo -e "${GREEN}✅ AWS credentials valid${NC}"
    echo -e "   Account: ${ACCOUNT_ID}"
    echo -e "   User: ${USER_ARN}"
else
    echo -e "${RED}❌ AWS credentials not configured or invalid${NC}"
    echo "   Run: aws configure"
    exit 1
fi
echo ""

# Check if tfvars file exists
echo -e "${YELLOW}📋 Checking configuration files...${NC}"
if [[ ! -f "$TFVARS_FILE" ]]; then
    echo -e "${YELLOW}⚠️  ${TFVARS_FILE} not found, using terraform.tfvars if available${NC}"
    if [[ -f "terraform.tfvars" ]]; then
        TFVARS_FILE="terraform.tfvars"
        echo -e "${GREEN}✅ Using terraform.tfvars${NC}"
    else
        echo -e "${RED}❌ No tfvars file found. Please create one from terraform.tfvars.example${NC}"
        exit 1
    fi
else
    echo -e "${GREEN}✅ Using ${TFVARS_FILE}${NC}"
fi
echo ""

# Format Terraform files
echo -e "${YELLOW}🎨 Formatting Terraform files...${NC}"
if terraform fmt -check -diff; then
    echo -e "${GREEN}✅ Terraform files are properly formatted${NC}"
else
    echo -e "${YELLOW}ℹ️  Formatting Terraform files...${NC}"
    terraform fmt
    echo -e "${GREEN}✅ Terraform files formatted${NC}"
fi
echo ""

# Initialize Terraform
echo -e "${YELLOW}🔧 Initializing Terraform...${NC}"
if terraform init; then
    echo -e "${GREEN}✅ Terraform initialized successfully${NC}"
else
    echo -e "${RED}❌ Terraform initialization failed${NC}"
    exit 1
fi
echo ""

# Validate Terraform configuration
echo -e "${YELLOW}🔍 Validating Terraform configuration...${NC}"
if terraform validate; then
    echo -e "${GREEN}✅ Terraform configuration is valid${NC}"
else
    echo -e "${RED}❌ Terraform validation failed${NC}"
    exit 1
fi
echo ""

# Check SSH key
echo -e "${YELLOW}🔑 Checking SSH key...${NC}"
SSH_KEY_PATH=$(grep 'ssh_public_key_path' "$TFVARS_FILE" | cut -d'"' -f2)
SSH_KEY_PATH_EXPANDED="${SSH_KEY_PATH/#\~/$HOME}"

if [[ -f "$SSH_KEY_PATH_EXPANDED" ]]; then
    echo -e "${GREEN}✅ SSH public key found at ${SSH_KEY_PATH}${NC}"
else
    echo -e "${RED}❌ SSH public key not found at ${SSH_KEY_PATH}${NC}"
    echo -e "${YELLOW}Generate SSH key with:${NC}"
    echo "   ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa"
    exit 1
fi
echo ""

# Create execution plan
echo -e "${YELLOW}📋 Creating Terraform execution plan...${NC}"
PLAN_FILE="validation-${ENVIRONMENT}.tfplan"

if terraform plan -var-file="$TFVARS_FILE" -out="$PLAN_FILE"; then
    echo -e "${GREEN}✅ Terraform plan created successfully${NC}"
else
    echo -e "${RED}❌ Terraform plan failed${NC}"
    exit 1
fi
echo ""

# Show plan summary
echo -e "${YELLOW}📊 Plan Summary:${NC}"
terraform show -json "$PLAN_FILE" | jq -r '
.resource_changes[] | 
select(.change.actions[] | contains("create")) | 
"  + \(.type).\(.name)"
' 2>/dev/null || terraform show "$PLAN_FILE" | grep -E "^\s*[+~-]" | head -20

echo ""

# Estimate costs
echo -e "${YELLOW}💰 Cost Estimation:${NC}"
INSTANCE_TYPE=$(grep 'instance_type' "$TFVARS_FILE" | cut -d'"' -f2)
VOLUME_SIZE=$(grep 'instance_volume_size' "$TFVARS_FILE" | awk '{print $3}')

echo -e "   Instance: ${INSTANCE_TYPE}"
echo -e "   EBS Volume: ${VOLUME_SIZE}GB"

if [[ "$INSTANCE_TYPE" == "t2.micro" ]]; then
    echo -e "${GREEN}   🎉 t2.micro is free tier eligible (750 hours/month)${NC}"
    echo -e "   Estimated monthly cost: ~\$2.40 (EBS volume only)"
elif [[ "$INSTANCE_TYPE" == "t3.micro" ]]; then
    echo -e "${GREEN}   🎉 t3.micro is free tier eligible (750 hours/month)${NC}"
    echo -e "   Estimated monthly cost: ~\$2.40 (EBS volume only)"
else
    echo -e "${YELLOW}   ⚠️  ${INSTANCE_TYPE} is not free tier eligible${NC}"
    echo -e "   Estimated monthly cost: ~\$10-20 (instance + EBS)"
fi
echo ""

# Security check
echo -e "${YELLOW}🔒 Security Check:${NC}"
if terraform show "$PLAN_FILE" | grep -q "0.0.0.0/0"; then
    echo -e "${YELLOW}   ⚠️  Some security groups allow access from anywhere (0.0.0.0/0)${NC}"
    echo -e "   This is expected for web services but review carefully"
else
    echo -e "${GREEN}   ✅ No overly permissive security groups detected${NC}"
fi
echo ""

# Cleanup plan file
rm -f "$PLAN_FILE"

# Final summary
echo -e "${GREEN}🎉 All validation checks passed!${NC}"
echo ""
echo -e "${BLUE}Next steps:${NC}"
echo -e "1. Review the plan output above"
echo -e "2. Verify the estimated costs are acceptable"
echo -e "3. Run deployment:"
echo -e "   ${YELLOW}terraform apply -var-file=\"$TFVARS_FILE\"${NC}"
echo ""
echo -e "4. After testing, cleanup with:"
echo -e "   ${YELLOW}terraform destroy -var-file=\"$TFVARS_FILE\"${NC}"
echo ""
echo -e "${GREEN}Happy deploying! 🚀${NC}"