# Staging Environment Configuration
aws_region   = "ap-south-1"
project_name = "job-tracker-staging"

# Instance Configuration
instance_type        = "t2.micro"
instance_volume_size = 20

# Network Configuration
vpc_cidr    = "10.1.0.0/16"
subnet_cidr = "10.1.1.0/24"

# Repository Configuration
repo_url = "https://github.com/parvez301/application-tracker.git"
branch   = "dev"

# Database Configuration (non-sensitive)
mongodb_username   = "admin"
mailgun_domain     = "sandboxf04c606a9f8d4ab6850dd37269b4791c.mailgun.org"
mailgun_from_email = "postmaster@sandboxf04c606a9f8d4ab6850dd37269b4791c.mailgun.org"

# Application Configuration
algorithm                   = "HS256"
access_token_expire_minutes = 30

# SSH Configuration
ssh_public_key_path  = "~/.ssh/id_rsa.pub"
ssh_private_key_path = "~/.ssh/id_rsa"