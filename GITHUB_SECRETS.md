# GitHub Repository Secrets Configuration

## 🔐 Required Secrets for CI/CD

Add these secrets in GitHub: Settings → Secrets and variables → Actions → New repository secret

### **AWS Configuration (OIDC - Secure Method)**
```
Name: AWS_ROLE_ARN
Value: [Will be generated after running terraform apply with github-oidc-role.tf]

# Example format:
# arn:aws:iam::286123791632:role/job-tracker-prod-github-actions-role
```

### **Alternative: AWS Credentials (Less Secure)**
```
# Only use if OIDC setup fails
Name: AWS_ACCESS_KEY_ID
Value: [Your AWS Access Key]

Name: AWS_SECRET_ACCESS_KEY  
Value: [Your AWS Secret Access Key]
```

### **Database Configuration**
```
Name: MONGODB_PASSWORD_STAGING
Value: password

Name: MONGODB_PASSWORD_PRODUCTION
Value: secure_production_password_123
```

### **API Keys** 
```
Name: GEMINI_API_KEY
Value: ***REMOVED***

Name: MAILGUN_API_KEY
Value: ***REMOVED***
```

### **Application Secrets**
```
Name: SECRET_KEY_STAGING
Value: your-secret-key-for-jwt-tokens-change-in-production

Name: SECRET_KEY_PRODUCTION
Value: super-secure-production-jwt-secret-key-change-this-in-prod-2024

Name: REACT_APP_API_URL
Value: http://your-domain.com/api/v1
```

### **Additional Mailgun Configuration** (Optional)
```
Name: MAILGUN_DOMAIN
Value: sandboxf04c606a9f8d4ab6850dd37269b4791c.mailgun.org

Name: MAILGUN_FROM_EMAIL
Value: postmaster@sandboxf04c606a9f8d4ab6850dd37269b4791c.mailgun.org
```

## 🚀 **Quick Setup Instructions**

### **Step 1: AWS Credentials**
1. Log into your AWS account (286123791632)
2. Go to IAM → Users → terraform-user
3. Go to "Security credentials" tab
4. Create new access key if needed
5. Copy Access Key ID and Secret Access Key

### **Step 2: Add to GitHub**
1. Go to https://github.com/parvez301/application-tracker/settings/secrets/actions
2. Click "New repository secret"
3. Add each secret from the list above

### **Step 3: Test the Setup**
```bash
# Push to dev branch to trigger staging deployment
git checkout dev
git push origin dev

# Check GitHub Actions tab to see workflow running
```

## 🔍 **Verification Checklist**

After adding secrets, verify:
- [ ] AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY added
- [ ] All password secrets added  
- [ ] API keys added
- [ ] React app URL configured
- [ ] GitHub Actions runs successfully on push

## 🛡️ **Security Notes**

- **Never commit secrets to code**
- **Use different passwords for staging vs production**
- **Rotate AWS keys periodically**
- **Use strong JWT secret keys** 
- **Consider AWS Secrets Manager** for production