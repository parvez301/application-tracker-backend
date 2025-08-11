#!/bin/bash

# Quick Setup Script for Terraform Testing
# This script helps you set up everything needed to test Terraform locally

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🔧 Job Tracker - Terraform Setup${NC}"
echo ""

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check and install prerequisites
echo -e "${YELLOW}📦 Checking prerequisites...${NC}"

# Check Terraform
if command_exists terraform; then
    echo -e "${GREEN}✅ Terraform is installed$(NC}"
    terraform version | head -1
else
    echo -e "${YELLOW}⚠️  Terraform not found. Installing...${NC}"
    if [[ "$OSTYPE" == "darwin"* ]]; then
        if command_exists brew; then
            brew install terraform
        else
            echo "Please install Homebrew first: https://brew.sh/"
            exit 1
        fi
    else
        echo "Please install Terraform manually: https://learn.hashicorp.com/tutorials/terraform/install-cli"
        exit 1
    fi
fi

# Check AWS CLI
if command_exists aws; then
    echo -e "${GREEN}✅ AWS CLI is installed${NC}"
    aws --version
else
    echo -e "${YELLOW}⚠️  AWS CLI not found. Installing...${NC}"
    if [[ "$OSTYPE" == "darwin"* ]]; then
        if command_exists brew; then
            brew install awscli
        else
            echo "Please install AWS CLI manually: https://aws.amazon.com/cli/"
            exit 1
        fi
    else
        echo "Please install AWS CLI manually: https://aws.amazon.com/cli/"
        exit 1
    fi
fi

# Check jq
if command_exists jq; then
    echo -e "${GREEN}✅ jq is installed${NC}"
else
    echo -e "${YELLOW}⚠️  jq not found. Installing...${NC}"
    if [[ "$OSTYPE" == "darwin"* ]]; then
        if command_exists brew; then
            brew install jq
        fi
    fi
fi

echo ""

# Check AWS credentials
echo -e "${YELLOW}🔑 Checking AWS configuration...${NC}"
if aws sts get-caller-identity &> /dev/null; then
    echo -e "${GREEN}✅ AWS credentials are configured${NC}"
else
    echo -e "${YELLOW}⚠️  AWS credentials not configured${NC}"
    echo "Please run: aws configure"
    echo "You'll need:"
    echo "- AWS Access Key ID"
    echo "- AWS Secret Access Key"
    echo "- Default region (e.g., ap-south-1)"
    echo ""
    read -p "Press Enter after configuring AWS credentials..."
    
    if aws sts get-caller-identity &> /dev/null; then
        echo -e "${GREEN}✅ AWS credentials verified${NC}"
    else
        echo "AWS credentials still not working. Please check your configuration."
        exit 1
    fi
fi

echo ""

# Check SSH key
echo -e "${YELLOW}🔐 Checking SSH key...${NC}"
if [[ -f ~/.ssh/id_rsa.pub ]]; then
    echo -e "${GREEN}✅ SSH key pair exists${NC}"
else
    echo -e "${YELLOW}⚠️  SSH key not found. Generating...${NC}"
    ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa -N ""
    echo -e "${GREEN}✅ SSH key pair generated${NC}"
fi

echo ""

# Setup Terraform variables
echo -e "${YELLOW}📝 Setting up Terraform configuration...${NC}"
cd terraform

if [[ ! -f terraform.tfvars ]]; then
    if [[ -f terraform.tfvars.example ]]; then
        cp terraform.tfvars.example terraform.tfvars
        echo -e "${GREEN}✅ Created terraform.tfvars from example${NC}"
        echo -e "${YELLOW}⚠️  Please edit terraform.tfvars with your actual values:${NC}"
        echo "   - Update repo_url with your GitHub repository"
        echo "   - Set secure passwords and API keys"
        echo "   - Configure your Mailgun domain"
        echo ""
        echo "Required API keys:"
        echo "- Google Gemini API: https://makersuite.google.com/app/apikey"
        echo "- Mailgun API: https://app.mailgun.com/app/account/security/api_keys"
        echo ""
    else
        echo -e "${YELLOW}⚠️  terraform.tfvars.example not found${NC}"
    fi
else
    echo -e "${GREEN}✅ terraform.tfvars already exists${NC}"
fi

echo ""

# Final instructions
echo -e "${GREEN}🎉 Setup complete!${NC}"
echo ""
echo -e "${BLUE}Next steps:${NC}"
echo -e "1. Edit terraform.tfvars with your actual values:"
echo -e "   ${YELLOW}nano terraform/terraform.tfvars${NC}"
echo ""
echo -e "2. Test your configuration:"
echo -e "   ${YELLOW}cd terraform && ./validate.sh${NC}"
echo ""
echo -e "3. Deploy (when ready):"
echo -e "   ${YELLOW}terraform apply${NC}"
echo ""
echo -e "4. Cleanup when done testing:"
echo -e "   ${YELLOW}terraform destroy${NC}"
echo ""
echo -e "${GREEN}Happy testing! 🚀${NC}"