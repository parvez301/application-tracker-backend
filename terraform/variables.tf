variable "aws_region" {
  description = "AWS region to deploy to"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Project name prefix for resources"
  type        = string
  default     = "job-tracker"
}

variable "vpc_cidr" {
  description = "CIDR block for the VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "subnet_cidr" {
  description = "CIDR block for the public subnet"
  type        = string
  default     = "10.0.1.0/24"
}

variable "ssh_public_key_path" {
  description = "Path to your SSH public key"
  type        = string
  default     = "~/.ssh/id_rsa.pub"
}

variable "ssh_private_key_path" {
  description = "Path to your SSH private key (for output convenience)"
  type        = string
  default     = "~/.ssh/id_rsa"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t2.micro"
}

variable "instance_volume_size" {
  description = "Root EBS volume size in GB"
  type        = number
  default     = 20
}

variable "repo_url" {
  description = "Git repository to clone on instance (optional)"
  type        = string
  default     = ""
}

variable "branch" {
  description = "Git branch to checkout (if repo_url provided)"
  type        = string
  default     = "main"
}

variable "public_key" {
  description = "SSH public key content"
  type        = string
}

# Database Configuration
variable "mongodb_username" {
  description = "MongoDB username"
  type        = string
  default     = "admin"
}

variable "mongodb_password" {
  description = "MongoDB password"
  type        = string
  sensitive   = true
}

# API Keys
variable "gemini_api_key" {
  description = "Google Gemini API key"
  type        = string
  sensitive   = true
}

variable "mailgun_api_key" {
  description = "Mailgun API key"
  type        = string
  sensitive   = true
}

variable "mailgun_domain" {
  description = "Mailgun domain"
  type        = string
}

variable "mailgun_from_email" {
  description = "Mailgun from email address"
  type        = string
}

# Application Configuration
variable "secret_key" {
  description = "JWT secret key"
  type        = string
  sensitive   = true
}

variable "algorithm" {
  description = "JWT algorithm"
  type        = string
  default     = "HS256"
}

variable "access_token_expire_minutes" {
  description = "JWT token expiration in minutes"
  type        = number
  default     = 30
}