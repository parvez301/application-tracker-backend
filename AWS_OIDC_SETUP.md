# AWS OIDC Setup Guide (Secure Authentication)

## 🔒 **Why OIDC is Better Than Access Keys**

### **Traditional Access Keys**
❌ Long-lived credentials  
❌ Can be leaked if exposed  
❌ Need to rotate regularly  
❌ Hard to track usage  

### **OIDC (OpenID Connect)**
✅ Short-lived tokens (15 minutes)  
✅ No stored credentials  
✅ Role-based access  
✅ Automatic rotation  
✅ Better audit trail  

## 🚀 **Setup Steps**

### **Step 1: Deploy OIDC Infrastructure**

```bash
cd terraform

# First, deploy the OIDC role (one-time setup)
terraform apply -target=aws_iam_openid_connect_provider.github
terraform apply -target=aws_iam_role.github_actions
terraform apply -target=aws_iam_role_policy_attachment.github_actions_ec2
terraform apply -target=aws_iam_role_policy_attachment.github_actions_iam
terraform apply -target=aws_iam_role_policy_attachment.github_actions_ecr

# Get the role ARN (you'll need this for GitHub)
terraform output github_actions_role_arn
```

### **Step 2: Add Role ARN to GitHub Secrets**

```bash
# The output from step 1 will be something like:
# arn:aws:iam::286123791632:role/job-tracker-prod-github-actions-role

# Add this as GitHub secret:
# Name: AWS_ROLE_ARN
# Value: arn:aws:iam::286123791632:role/job-tracker-prod-github-actions-role
```

### **Step 3: Test the Setup**

```bash
# Push to dev branch to test staging deployment
git checkout dev
git add .
git commit -m "test: OIDC authentication setup"
git push origin dev

# Check GitHub Actions tab - should authenticate without access keys!
```

## 🛡️ **Security Benefits**

### **Repository Restrictions**
The IAM role is configured to only accept tokens from:
- `parvez301/application-tracker` repository
- `prod` and `dev` branches only
- GitHub Actions environment only

### **Permission Boundaries**
The role has exactly the permissions needed:
- EC2 full access (for infrastructure)
- IAM full access (for role management)
- ECR full access (for Docker images)

### **Time-Limited Access**
- Tokens expire in 15 minutes
- New token generated for each workflow run
- No long-lived credentials to manage

## 🔧 **Troubleshooting**

### **Common Issues**

#### **Issue 1: "Error: no identity-based policy allows sts:AssumeRoleWithWebIdentity"**
```bash
# Solution: Ensure the OIDC provider is created first
terraform apply -target=aws_iam_openid_connect_provider.github
```

#### **Issue 2: "Could not assume role with OIDC"**
```bash
# Solution: Check the repository and branch names in the trust policy
# Ensure you're pushing from the correct repository and branch
```

#### **Issue 3: "Role ARN not found"**
```bash
# Solution: Run terraform output to get the correct ARN
terraform output github_actions_role_arn
```

### **Fallback to Access Keys**
If OIDC setup fails, you can temporarily use access keys:

```bash
# Create IAM user with programmatic access
aws iam create-user --user-name github-actions-user
aws iam attach-user-policy --user-name github-actions-user --policy-arn arn:aws:iam::aws:policy/AmazonEC2FullAccess
aws iam attach-user-policy --user-name github-actions-user --policy-arn arn:aws:iam::aws:policy/IAMFullAccess
aws iam create-access-key --user-name github-actions-user

# Add AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY to GitHub secrets
```

## 📊 **Comparison**

| Method | Security | Setup Complexity | Maintenance |
|--------|----------|------------------|-------------|
| **OIDC** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Access Keys** | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ |

## 🎯 **Quick Setup Summary**

```bash
# 1. Deploy OIDC infrastructure
terraform apply -target=aws_iam_openid_connect_provider.github -target=aws_iam_role.github_actions

# 2. Get role ARN
terraform output github_actions_role_arn

# 3. Add to GitHub secrets as AWS_ROLE_ARN
# https://github.com/parvez301/application-tracker/settings/secrets/actions

# 4. Test deployment
git push origin dev
```

**That's it! No access keys needed!** 🎉