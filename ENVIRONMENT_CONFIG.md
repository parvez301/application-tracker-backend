# Environment Configuration Guide

## 🏠 **Local Development vs AWS Deployment**

Your `.env` file is **perfect for local development**, but AWS deployment needs different values. Here's how it's handled automatically:

## 📊 **Configuration Comparison**

| Service | Local (.env) | AWS Deployment | How It's Handled |
|---------|--------------|----------------|------------------|
| **MongoDB** | `localhost:27017` | `mongodb:27017` | Docker Compose service names |
| **Temporal** | `localhost:7233` | `temporal:7233` | Docker Compose service names |
| **Frontend API** | `localhost:8000` | `PUBLIC_IP:8000` | Auto-detected public IP |
| **Backend** | `localhost:8000` | `0.0.0.0:8000` | Binds to all interfaces |

## 🔧 **How Terraform Handles This Automatically**

### **1. Docker Compose Network**
```yaml
# AWS deployment uses Docker internal networking
backend:
  environment:
    - MONGODB_URL=mongodb://admin:password@mongodb:27017/jobtracker
    - TEMPORAL_HOST=temporal:7233
  networks: [app-network]

mongodb:
  hostname: mongodb  # Other containers reach it as 'mongodb:27017'
  networks: [app-network]
```

### **2. Public IP Auto-Detection**
```bash
# In user_data.sh - runs on AWS instance startup
PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)
sed -i "s|localhost:8000|$PUBLIC_IP:8000|g" docker-compose.yml
```

### **3. Port Mapping**
```yaml
# AWS exposes services on public IP
frontend:
  ports:
    - "3000:3000"  # Maps to PUBLIC_IP:3000
backend:
  ports:
    - "8000:8000"  # Maps to PUBLIC_IP:8000
```

## ✅ **What You Don't Need to Change**

### **Keep Your .env File As-Is**
```bash
# This stays exactly the same for local development
MONGODB_URL=mongodb://localhost:27017/jobtracker
TEMPORAL_HOST=localhost:7233
REACT_APP_API_URL=http://localhost:8000/api/v1
```

### **Terraform Handles All AWS Configuration**
- ✅ Service discovery (container names)
- ✅ Public IP detection
- ✅ Port mapping
- ✅ Network configuration
- ✅ Environment variables

## 🚀 **GitHub Secrets Needed**

Only these values need to be different between environments:

### **Secrets That Change Between Environments**
```
MONGODB_PASSWORD_STAGING=password
MONGODB_PASSWORD_PRODUCTION=secure_prod_password

SECRET_KEY_STAGING=your-secret-key-for-jwt-tokens-change-in-production  
SECRET_KEY_PRODUCTION=super-secure-production-key-2024

REACT_APP_API_URL=will-be-auto-detected  # Not needed as secret
```

### **Secrets That Stay The Same**
```
GEMINI_API_KEY=***REMOVED***
MAILGUN_API_KEY=***REMOVED***
```

## 🔄 **Runtime Environment Resolution**

### **Local Development (your machine)**
```
docker-compose up  # Uses localhost values from .env
```

### **AWS Deployment (Terraform)**
```bash
# 1. Terraform creates EC2 instance
# 2. user_data.sh runs on instance startup
# 3. Detects public IP: 13.233.123.45
# 4. Updates docker-compose.yml:
#    localhost:8000 → 13.233.123.45:8000
# 5. Starts containers with correct networking
```

## 📱 **Final URLs**

### **Local Development**
- Frontend: http://localhost:3001
- Backend: http://localhost:8000
- Temporal: http://localhost:8083

### **AWS Deployment**
- Frontend: http://13.233.123.45:3000
- Backend: http://13.233.123.45:8000  
- Temporal: http://13.233.123.45:8083

## 🎯 **Summary**

**You don't need to change anything!**

- ✅ Your `.env` file stays the same
- ✅ Terraform automatically handles AWS networking
- ✅ Docker Compose uses service names internally
- ✅ Public IP is auto-detected and configured
- ✅ Only API keys and passwords go in GitHub Secrets

**The magic happens in `user_data.sh` which runs when your AWS instance starts up!** 🪄