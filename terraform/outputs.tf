output "vpc_id" {
  description = "VPC ID"
  value       = aws_vpc.main.id
}

// Trimmed outputs to only resources in this module