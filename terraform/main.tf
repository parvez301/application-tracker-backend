terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# Data source for existing VPC
data "aws_vpc" "existing" {
  id = var.vpc_id
}

# Data source for existing subnet
data "aws_subnet" "existing" {
  id = var.subnet_id
}

# Data source for existing key pair
data "aws_key_pair" "existing" {
  key_name = var.key_name
}

# Security group for the application
resource "aws_security_group" "app_sg" {
  name_prefix = "job-tracker-"
  description = "Security group for Job Tracker application"
  vpc_id      = data.aws_vpc.existing.id

  # SSH access
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "SSH access"
  }

  # HTTP access
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "HTTP access for frontend"
  }

  # HTTPS access
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "HTTPS access"
  }

  # Backend API
  ingress {
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Backend API"
  }

  # Temporal UI
  ingress {
    from_port   = 8083
    to_port     = 8083
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Temporal UI"
  }

  # MongoDB (optional, for debugging)
  ingress {
    from_port   = 27017
    to_port     = 27017
    protocol    = "tcp"
    cidr_blocks = [data.aws_vpc.existing.cidr_block]
    description = "MongoDB access (internal)"
  }

  # All outbound traffic
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
    description = "All outbound traffic"
  }

  tags = {
    Name        = "job-tracker-sg"
    Environment = var.environment
    Project     = "job-tracker"
  }
}

# User data script for initial setup
locals {
  user_data = base64encode(templatefile("${path.module}/user_data.sh", {
    environment = var.environment
  }))
}

# EC2 Instance
resource "aws_instance" "job_tracker" {
  ami           = var.ami_id
  instance_type = var.instance_type
  key_name      = data.aws_key_pair.existing.key_name
  subnet_id     = data.aws_subnet.existing.id
  
  vpc_security_group_ids = [aws_security_group.app_sg.id]
  
  user_data                   = local.user_data
  user_data_replace_on_change = true
  
  metadata_options {
    http_endpoint = "enabled"
    http_tokens   = "required"
    http_put_response_hop_limit = 2
  }

  root_block_device {
    volume_type = "gp3"
    volume_size = 20
    encrypted   = true
    
    tags = {
      Name = "job-tracker-root"
    }
  }

  tags = {
    Name        = "job-tracker-app"
    Environment = var.environment
    Project     = "job-tracker"
    ManagedBy   = "terraform"
  }
}

# Optional: Elastic IP (if you want static IP)
resource "aws_eip" "job_tracker_eip" {
  count    = var.use_elastic_ip ? 1 : 0
  instance = aws_instance.job_tracker.id
  domain   = "vpc"

  tags = {
    Name        = "job-tracker-eip"
    Environment = var.environment
    Project     = "job-tracker"
  }
}