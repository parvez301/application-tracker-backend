# Production Environment Configuration
aws_region   = "ap-south-1"
project_name = "job-tracker-prod"

# Instance Configuration
instance_type        = "t3.small"
instance_volume_size = 30

# Network Configuration
vpc_cidr    = "10.0.0.0/16"
subnet_cidr = "10.0.1.0/24"

# Repository Configuration
repo_url = "https://github.com/parvez301/application-tracker.git"
branch   = "prod"

# Database Configuration (non-sensitive)
mongodb_username   = "admin"
mailgun_domain     = "your-production-domain.mailgun.org"
mailgun_from_email = "noreply@your-production-domain.mailgun.org"

# Application Configuration
algorithm                   = "HS256"
access_token_expire_minutes = 60

# SSH Configuration
ssh_public_key_path  = "~/.ssh/id_rsa.pub"
ssh_private_key_path = "~/.ssh/id_rsa"