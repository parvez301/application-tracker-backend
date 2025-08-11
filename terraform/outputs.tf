output "instance_id" {
  description = "ID of the EC2 instance"
  value       = aws_instance.job_tracker.id
}

output "instance_public_ip" {
  description = "Public IP address of the EC2 instance"
  value       = aws_instance.job_tracker.public_ip
}

output "instance_private_ip" {
  description = "Private IP address of the EC2 instance"
  value       = aws_instance.job_tracker.private_ip
}

output "instance_public_dns" {
  description = "Public DNS name of the EC2 instance"
  value       = aws_instance.job_tracker.public_dns
}

output "elastic_ip" {
  description = "Elastic IP address (if created)"
  value       = var.use_elastic_ip ? aws_eip.job_tracker_eip[0].public_ip : null
}

output "security_group_id" {
  description = "ID of the security group"
  value       = aws_security_group.app_sg.id
}

output "application_urls" {
  description = "Application URLs"
  value = {
    frontend    = "http://${aws_instance.job_tracker.public_ip}:80"
    backend     = "http://${aws_instance.job_tracker.public_ip}:8000"
    temporal_ui = "http://${aws_instance.job_tracker.public_ip}:8083"
  }
}