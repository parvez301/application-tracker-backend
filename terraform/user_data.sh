#!/bin/bash
set -e

# Update system
apt-get update
apt-get upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh
usermod -aG docker ubuntu
systemctl enable docker
systemctl start docker

# Install Docker Compose
curl -L "https://github.com/docker/compose/releases/download/v2.24.7/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
chmod +x /usr/local/bin/docker-compose

# Install Git
apt-get install -y git

# Create application directory
mkdir -p /opt/job-tracker
chown ubuntu:ubuntu /opt/job-tracker

# Install Node.js (for any local development needs)
curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
apt-get install -y nodejs

# Install Python and pip
apt-get install -y python3 python3-pip python3-venv

# Create a deployment script
cat > /opt/job-tracker/deploy.sh << 'EOF'
#!/bin/bash
set -e

echo "Starting deployment..."
cd /opt/job-tracker

# Extract deployment package
if [ -f /tmp/deployment.tar.gz ]; then
    tar -xzf /tmp/deployment.tar.gz
    rm /tmp/deployment.tar.gz
fi

# Get public IP
PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 || echo "localhost")
echo "Using public IP: $PUBLIC_IP"

# Update docker-compose with public IP
if [ -f docker-compose.prod.yml ]; then
    sed -i "s|REACT_APP_API_URL: .*|REACT_APP_API_URL: http://$PUBLIC_IP:8000/api/v1|g" docker-compose.prod.yml
    sed -i "s|TEMPORAL_CORS_ORIGINS=.*|TEMPORAL_CORS_ORIGINS=http://$PUBLIC_IP:80,http://$PUBLIC_IP:3000|g" docker-compose.prod.yml
fi

# Stop existing containers
docker-compose -f docker-compose.prod.yml down 2>/dev/null || true

# Start application
echo "Starting application stack..."
docker-compose -f docker-compose.prod.yml up -d --build

# Wait and show status
sleep 30
echo "=== Container Status ==="
docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

echo "=== Application URLs ==="
echo "Frontend:    http://$PUBLIC_IP"
echo "Backend:     http://$PUBLIC_IP:8000"
echo "Temporal UI: http://$PUBLIC_IP:8083"
EOF

chmod +x /opt/job-tracker/deploy.sh
chown ubuntu:ubuntu /opt/job-tracker/deploy.sh

# Setup log rotation
cat > /etc/logrotate.d/job-tracker << 'EOF'
/opt/job-tracker/logs/*.log {
    daily
    rotate 7
    compress
    missingok
    notifempty
    create 644 ubuntu ubuntu
}
EOF

# Create logs directory
mkdir -p /opt/job-tracker/logs
chown ubuntu:ubuntu /opt/job-tracker/logs

echo "Instance setup complete!"