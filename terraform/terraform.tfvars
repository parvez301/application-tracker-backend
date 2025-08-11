# Job Tracker Terraform Variables - Using Actual Working Values
# Based on .env file configuration

# AWS Configuration
aws_region   = "ap-south-1"
project_name = "job-tracker-prod"

# Instance Configuration (Free tier for testing)
instance_type        = "t2.micro"
instance_volume_size = 20

# Network Configuration
vpc_cidr    = "10.0.0.0/16"
subnet_cidr = "10.0.1.0/24"

# SSH Configuration
ssh_public_key_path  = "~/.ssh/id_rsa.pub"
ssh_private_key_path = "~/.ssh/id_rsa"

# Repository Configuration - Using PROD branch only
repo_url = "https://github.com/parvez301/application-tracker.git"
branch   = "prod"

# Database Configuration
mongodb_username = "admin"
mongodb_password = "password"

# API Keys (from your working .env)
gemini_api_key     = "***REMOVED***"
mailgun_api_key    = "***REMOVED***"
mailgun_domain     = "sandboxf04c606a9f8d4ab6850dd37269b4791c.mailgun.org"
mailgun_from_email = "postmaster@sandboxf04c606a9f8d4ab6850dd37269b4791c.mailgun.org"

# Application Configuration
secret_key                  = "your-secret-key-for-jwt-tokens-change-in-production"
algorithm                   = "HS256"
access_token_expire_minutes = 30