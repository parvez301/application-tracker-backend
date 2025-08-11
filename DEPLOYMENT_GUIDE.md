# Job Tracker - AWS Deployment Guide

**AWS Account ID**: `286123791632`  
**Region**: `ap-south-1` (Mumbai)  
**Repository**: `https://github.com/parvez301/application-tracker.git`

## 🌿 **Branch Strategy**

### **Branch Structure**
- **`prod`** - Production branch (deploys to production environment)
- **`dev`** - Development branch (deploys to staging environment)

### **CI/CD Workflow**
- **Push to `dev`** → Triggers staging deployment
- **Push to `prod`** → Triggers production deployment  
- **Pull requests to `prod`** → Runs tests and validation

## ✅ **Pre-Deployment Checklist**

### **1. AWS CLI Configuration**
```bash
# Configure AWS CLI with your new account
aws configure

# Test connection
aws sts get-caller-identity
# Should show Account: 286123791632
```

### **2. Verify SSH Key**
```bash
# SSH key should already exist
ls ~/.ssh/id_rsa.pub
# ✅ Key exists and configured in terraform.tfvars
```

### **3. Repository Setup**
```bash
# Initialize and push to your GitHub repository
cd /Users/parvezalam/Desktop/application_tracker

git init
git add .
git commit -m "Initial commit: Job application tracker with Terraform"
git remote add origin git@github.com:parvez301/application-tracker.git

# Create and push prod branch (production)
git branch -M prod
git push -u origin prod

# Create and push dev branch (development/staging)
git checkout -b dev
git push -u origin dev

# Set prod as default branch for production deployments
git checkout prod
```

## 🚀 **Deployment Steps**

### **Step 1: Deploy Infrastructure**
```bash
cd terraform

# Initialize Terraform (first time only)
terraform init

# Review deployment plan
terraform plan

# Deploy infrastructure
terraform apply
# Type 'yes' when prompted
```

### **Step 2: Get Deployment Information**
After successful deployment, Terraform will output:
```bash
# Example output:
instance_id = "i-0123456789abcdef0"
public_ip = "13.233.123.45"
ssh_command = "ssh -i ~/.ssh/id_rsa ec2-user@13.233.123.45"

app_urls = {
  "frontend" = "http://13.233.123.45:3000"
  "backend_api" = "http://13.233.123.45:8000"
  "temporal_ui" = "http://13.233.123.45:8083"
}
```

### **Step 3: Verify Deployment**
```bash
# SSH into the instance
ssh -i ~/.ssh/id_rsa ec2-user@YOUR_PUBLIC_IP

# Check if services are running
sudo docker ps

# Check deployment logs
sudo cat /var/log/user-data.log
```

## 🌐 **Access Your Application**

After deployment (5-10 minutes for full startup):

- **Frontend**: http://YOUR_PUBLIC_IP:3000
- **Backend API**: http://YOUR_PUBLIC_IP:8000/docs
- **Temporal UI**: http://YOUR_PUBLIC_IP:8083

## 💰 **Cost Information**

### **Monthly Costs (Mumbai Region)**
- **EC2 t2.micro**: ₹0 (Free tier - 750 hours/month)
- **EBS 20GB**: ~₹200 ($2.40)
- **Elastic IP**: ₹0 (while attached)
- **Data Transfer**: First 1GB free
- **Total**: ~₹200/month ($2.40)

### **Free Tier Eligible**
✅ Your new AWS account gets 12 months of free tier benefits!

## 🔧 **Configuration Details**

### **Environment Variables Used**
- MongoDB Password: `password` (from .env)
- Gemini API Key: `AIzaSy...` (your working key)
- Mailgun API Key: `1b2c93...` (your working key)
- Mailgun Domain: `sandboxf04c606a9f8d4ab6850dd37269b4791c.mailgun.org`

### **Infrastructure Created**
- VPC: `job-tracker-prod-vpc` (10.0.0.0/16)
- Subnet: `job-tracker-prod-public-subnet` (10.0.1.0/24)
- Security Group: Web access (80, 443, 22, 3000, 8000, 8083, 7233)
- EC2 Instance: `t2.micro` with 20GB EBS volume
- Elastic IP: Static public IP address

## 🐛 **Troubleshooting**

### **Common Issues**

#### **Issue 1: AWS Permissions**
```bash
# Error: UnauthorizedOperation
# Solution: Ensure your IAM user has EC2 permissions
aws iam list-attached-user-policies --user-name terraform-user
```

#### **Issue 2: Services Not Starting**
```bash
# SSH into instance and check logs
ssh -i ~/.ssh/id_rsa ec2-user@YOUR_PUBLIC_IP
sudo tail -f /var/log/user-data.log
sudo docker-compose logs
```

#### **Issue 3: Application Not Loading**
```bash
# Check if all containers are running
sudo docker ps

# Restart services if needed
cd /opt/job-tracker-prod
sudo docker-compose down
sudo docker-compose up -d
```

### **Check Service Status**
```bash
# On the EC2 instance
sudo systemctl status docker
sudo docker-compose ps
curl http://localhost:8000/health  # Backend health
curl http://localhost:3000         # Frontend
```

## 🔒 **Security Recommendations**

### **After Deployment**
1. **Restrict SSH access** to your IP only
2. **Use HTTPS** with SSL certificates (Let's Encrypt)
3. **Update passwords** from defaults
4. **Enable CloudWatch** monitoring
5. **Set up automated backups**

### **Production Hardening** (Optional)
```bash
# Use production configuration
terraform apply -var-file="production.tfvars"
```

## 🧹 **Cleanup (When Testing Complete)**

### **Destroy Infrastructure**
```bash
cd terraform
terraform destroy
# Type 'yes' when prompted

# This will delete all AWS resources and stop billing
```

### **Estimated Cleanup Time**
- Terraform destroy: 2-3 minutes
- All resources removed
- Billing stops immediately

## 📞 **Support**

If you encounter issues:

1. **Check AWS Console**: EC2 → Instances
2. **Review logs**: SSH into instance and check `/var/log/user-data.log`
3. **Verify permissions**: Ensure IAM user has required policies
4. **Check costs**: AWS Billing Dashboard

## 🎉 **Next Steps**

After successful deployment:

1. **Test all functionality** - create applications, test AI features
2. **Set up monitoring** - CloudWatch, application logs
3. **Configure domain** (optional) - Route 53 for custom domain
4. **Set up CI/CD** - GitHub Actions for automated deployments
5. **Production hardening** - SSL, security groups, backups

---

**Ready to deploy!** 🚀

Run `terraform apply` when you're ready to create your infrastructure!