# AWS Configuration
aws_region = "ap-south-1"

# Environment
environment = "production"

# Instance Configuration
ami_id        = "ami-0f918f7e67a3323f0"
instance_type = "t2.medium"
key_name      = "postfix_ssh"

# Network Configuration
vpc_id    = "vpc-0070d42da3b2266f8"
subnet_id = "subnet-001abc81c15b26828"

# Optional: Use Elastic IP for static IP
use_elastic_ip = false

# Security: Restrict SSH access (optional)
# allowed_ssh_cidr = ["YOUR_IP/32"]