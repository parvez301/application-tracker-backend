# Branch Configuration Reference

## 🌿 **Branch Strategy Summary**

| Branch | Environment | Terraform Config | Purpose |
|--------|-------------|------------------|---------|
| `prod` | Production | `production.tfvars` | Production deployments |
| `dev` | Staging | `staging.tfvars` | Development/testing |

## 📁 **Terraform Configurations**

### **Production Branch (`prod`)**
```hcl
# production.tfvars
project_name = "job-tracker-prod"
instance_type = "t3.small"
instance_volume_size = 30
vpc_cidr = "10.0.0.0/16"
branch = "prod"
```

### **Development Branch (`dev`)**
```hcl
# staging.tfvars  
project_name = "job-tracker-staging"
instance_type = "t2.micro"
instance_volume_size = 20
vpc_cidr = "10.1.0.0/16" 
branch = "dev"
```

## 🚀 **Deployment Commands**

### **Deploy to Staging (dev branch)**
```bash
git checkout dev
git push origin dev  # Triggers GitHub Actions

# Or manual deployment:
terraform apply -var-file="staging.tfvars"
```

### **Deploy to Production (prod branch)**
```bash
git checkout prod  
git push origin prod  # Triggers GitHub Actions

# Or manual deployment:
terraform apply -var-file="production.tfvars"
```

## 🔄 **GitHub Actions Triggers**

### **Automated Deployments**
- **`dev` branch push** → Staging environment
- **`prod` branch push** → Production environment
- **PR to `prod`** → Run tests only

### **Manual Deployments**
```bash
# Stage changes in dev
git checkout dev
git add .
git commit -m "feature: new functionality"
git push origin dev

# Promote to production
git checkout prod
git merge dev
git push origin prod
```

## 🛡️ **Environment Variables**

Both environments use the same API keys but different:
- Project names (staging vs prod)
- Instance sizes (t2.micro vs t3.small)
- VPC CIDR ranges (10.1.x.x vs 10.0.x.x)
- Volume sizes (20GB vs 30GB)

## 📊 **Cost Comparison**

| Environment | Instance | Storage | Monthly Cost |
|-------------|----------|---------|--------------|
| Staging (dev) | t2.micro | 20GB | ~₹200 ($2.40) |
| Production (prod) | t3.small | 30GB | ~₹1,500 ($18) |

*Staging is free tier eligible for first year!*