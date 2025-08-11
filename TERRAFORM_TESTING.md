# Testing Terraform Locally

This guide shows you how to test and validate your Terraform configuration locally before deploying to AWS.

## Prerequisites

1. **Install Terraform**
   ```bash
   # macOS (using Homebrew)
   brew install terraform
   
   # Verify installation
   terraform version
   ```

2. **Install AWS CLI**
   ```bash
   # macOS (using Homebrew)
   brew install awscli
   
   # Configure AWS credentials
   aws configure
   ```

3. **Generate SSH Key Pair (if you don't have one)**
   ```bash
   ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa
   ```

## Step-by-Step Testing Process

### 1. Setup Configuration Files

```bash
cd terraform

# Create your variables file from the example
cp terraform.tfvars.example terraform.tfvars

# Edit the file with your actual values
nano terraform.tfvars
```

### 2. Validate Terraform Syntax

```bash
# Format the configuration files
terraform fmt

# Validate the configuration
terraform validate
```

Expected output:
```
Success! The configuration is valid.
```

### 3. Initialize Terraform

```bash
# Initialize the working directory
terraform init
```

This will:
- Download required provider plugins (AWS)
- Initialize the backend
- Create `.terraform` directory

### 4. Plan the Deployment (Dry Run)

```bash
# Create an execution plan
terraform plan

# Save the plan to a file for review
terraform plan -out=test.tfplan

# Review the saved plan in detail
terraform show test.tfplan
```

The plan will show:
- Resources to be created (+)
- Resources to be modified (~)
- Resources to be destroyed (-)

### 5. Validate Resources Without Deploying

```bash
# Use terraform console to test expressions
terraform console

# Example commands in console:
> var.project_name
> data.aws_availability_zones.available.names
> aws_vpc.main.cidr_block
```

### 6. Test with Terraform Graph

```bash
# Generate dependency graph
terraform graph | dot -Tpng > graph.png

# Or view as text
terraform graph
```

### 7. Validate AWS Credentials and Permissions

```bash
# Test AWS connectivity
aws sts get-caller-identity

# Test specific permissions
aws ec2 describe-regions
aws ec2 describe-availability-zones --region ap-south-1
```

## Cost Estimation

### Using AWS Pricing Calculator
1. Go to [AWS Pricing Calculator](https://calculator.aws/)
2. Add the resources from your Terraform plan:
   - EC2 t2.micro instance (Free tier eligible)
   - EBS volume (20GB)
   - Elastic IP
   - Data transfer

### Expected Monthly Cost (Free Tier)
```
EC2 t2.micro: $0 (750 hours free)
EBS 20GB: ~$2.40
Elastic IP: $0 (while attached)
Data transfer: $0 (1GB free)
Total: ~$2.40/month
```

## Testing Without AWS Deployment

### 1. Use LocalStack (Advanced)

Install LocalStack to simulate AWS services locally:

```bash
# Install localstack
pip install localstack

# Start localstack
localstack start

# Configure terraform to use localstack
export AWS_ACCESS_KEY_ID=test
export AWS_SECRET_ACCESS_KEY=test
export AWS_DEFAULT_REGION=us-east-1

# Update provider configuration
terraform init
terraform plan
```

### 2. Terraform Validation Scripts

Create a validation script:

```bash
#!/bin/bash
# validate-terraform.sh

echo "🔧 Formatting Terraform files..."
terraform fmt -check -diff

echo "🔍 Validating Terraform configuration..."
if terraform validate; then
    echo "✅ Terraform validation successful"
else
    echo "❌ Terraform validation failed"
    exit 1
fi

echo "📋 Creating execution plan..."
if terraform plan -out=test.tfplan; then
    echo "✅ Terraform plan successful"
    
    echo "📊 Plan summary:"
    terraform show -json test.tfplan | jq '.resource_changes[] | {action: .change.actions[0], type: .type, name: .name}'
else
    echo "❌ Terraform plan failed"
    exit 1
fi

echo "🧹 Cleaning up plan file..."
rm -f test.tfplan

echo "✅ All Terraform tests passed!"
```

Make it executable and run:
```bash
chmod +x validate-terraform.sh
./validate-terraform.sh
```

## Common Testing Scenarios

### 1. Test Variable Validation

```bash
# Test with invalid instance type
terraform plan -var="instance_type=invalid"

# Test with missing required variables
terraform plan
```

### 2. Test Different Environments

```bash
# Test staging configuration
terraform plan -var-file="staging.tfvars"

# Test production configuration
terraform plan -var-file="production.tfvars"
```

### 3. Test Resource Dependencies

```bash
# Generate and review dependency graph
terraform graph > dependencies.dot

# Check for circular dependencies
terraform graph | grep -E "digraph|}"
```

## Pre-Deployment Checklist

Before running `terraform apply`:

- [ ] ✅ Terraform validation passes
- [ ] ✅ Plan review completed
- [ ] ✅ Cost estimation acceptable
- [ ] ✅ AWS credentials configured
- [ ] ✅ SSH key pair exists
- [ ] ✅ All variables properly set
- [ ] ✅ Repository URL updated (if using Git)
- [ ] ✅ Domain/email configurations updated
- [ ] ✅ Backup strategy planned

## Safe Deployment Process

### 1. Deploy with Confirmation

```bash
# Apply with auto-approval disabled (safer)
terraform apply

# Review the plan when prompted and type 'yes'
```

### 2. Target Specific Resources (Testing)

```bash
# Deploy only networking first
terraform apply -target=aws_vpc.main -target=aws_subnet.public

# Then deploy the instance
terraform apply -target=aws_instance.main
```

### 3. Monitor Deployment

```bash
# Watch the deployment progress
terraform apply | tee deployment.log

# Check AWS console for resource creation
aws ec2 describe-instances --region ap-south-1
```

## Cleanup and Destroy

When testing is complete:

```bash
# Destroy all resources
terraform destroy

# Or destroy specific resources
terraform destroy -target=aws_instance.main
```

## Troubleshooting Common Issues

### Issue: "No valid credential sources found"
**Solution:**
```bash
aws configure
# Enter your AWS Access Key ID, Secret Key, and region
```

### Issue: "Invalid instance type"
**Solution:** Check the validation in `variables.tf` and use t2.micro, t2.small, t3.micro, or t3.small.

### Issue: "SSH key not found"
**Solution:**
```bash
# Generate SSH key
ssh-keygen -t rsa -b 4096 -f ~/.ssh/id_rsa

# Update terraform.tfvars with correct path
ssh_public_key_path = "~/.ssh/id_rsa.pub"
```

### Issue: "Region not supported"
**Solution:** Update `aws_region` in your tfvars file to a supported region.

## Advanced Testing with Terratest

For comprehensive infrastructure testing, consider using Terratest:

```go
// test/terraform_test.go
package test

import (
    "testing"
    "github.com/gruntwork-io/terratest/modules/terraform"
    "github.com/stretchr/testify/assert"
)

func TestTerraformInfrastructure(t *testing.T) {
    terraformOptions := &terraform.Options{
        TerraformDir: "../terraform",
        VarFiles:     []string{"terraform.tfvars"},
    }

    defer terraform.Destroy(t, terraformOptions)
    terraform.InitAndApply(t, terraformOptions)

    // Test outputs
    publicIP := terraform.Output(t, terraformOptions, "public_ip")
    assert.NotEmpty(t, publicIP)
}
```

This comprehensive testing approach ensures your infrastructure is properly configured before deployment! 🚀