#!/bin/bash
set -e

# Simple deployment script for GitHub Actions or local use
INSTANCE_IP="13.201.95.214"
SSH_KEY_PATH="${SSH_KEY_PATH:-~/.ssh/postfix_ssh.pem}"
EC2_USER="ubuntu"

echo "=== Job Tracker Deployment ==="
echo "Instance IP: $INSTANCE_IP"

# Create deployment package
echo "[1/3] Creating deployment package..."
rm -f deployment.tar.gz
tar -czf deployment.tar.gz \
    --exclude='.git' \
    --exclude='node_modules' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.env' \
    --exclude='deployment.log' \
    --exclude='terraform' \
    --exclude='.github' \
    backend/ frontend/ workflows/ docker-compose.prod.yml

echo "Package size: $(du -h deployment.tar.gz | cut -f1)"

# Upload deployment package
echo "[2/3] Uploading to server..."
scp -i "$SSH_KEY_PATH" -o StrictHostKeyChecking=no deployment.tar.gz "$EC2_USER@$INSTANCE_IP:/tmp/"

# Deploy on server
echo "[3/3] Deploying application..."
ssh -i "$SSH_KEY_PATH" -o StrictHostKeyChecking=no "$EC2_USER@$INSTANCE_IP" << 'REMOTE_SCRIPT'
set -e

# Navigate to deployment directory
cd /opt/job-tracker 2>/dev/null || {
    sudo mkdir -p /opt/job-tracker
    sudo chown ubuntu:ubuntu /opt/job-tracker
    cd /opt/job-tracker
}

# Extract deployment package
if [ -f /tmp/deployment.tar.gz ]; then
    echo "Extracting deployment package..."
    tar -xzf /tmp/deployment.tar.gz
    rm /tmp/deployment.tar.gz
else
    echo "Error: deployment package not found"
    exit 1
fi

# Create environment file
cat > .env << 'ENV_EOF'
# MongoDB Configuration
MONGODB_USERNAME=admin
MONGODB_PASSWORD=password

# API Keys  
GEMINI_API_KEY=${GEMINI_API_KEY}
MAILGUN_API_KEY=${MAILGUN_API_KEY}
MAILGUN_DOMAIN=sandboxf04c606a9f8d4ab6850dd37269b4791c.mailgun.org
MAILGUN_FROM_EMAIL=postmaster@sandboxf04c606a9f8d4ab6850dd37269b4791c.mailgun.org

# Application Configuration
SECRET_KEY=secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
ENVIRONMENT=production

# Frontend Configuration
REACT_APP_API_URL=http://13.201.95.214:8000/api/v1
ENV_EOF

# Get public IP and update configuration
PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 || echo "13.201.95.214")
echo "Using public IP: $PUBLIC_IP"

# Update CORS origins for Temporal UI
if [ -f docker-compose.prod.yml ]; then
    sed -i "s|TEMPORAL_CORS_ORIGINS=.*|TEMPORAL_CORS_ORIGINS=http://$PUBLIC_IP:80,http://$PUBLIC_IP:3000|g" docker-compose.prod.yml
fi

# Stop existing containers
echo "Stopping existing containers..."
docker-compose -f docker-compose.prod.yml down 2>/dev/null || true

# Start application
echo "Starting application stack..."
docker-compose -f docker-compose.prod.yml up -d --build

# Wait for services to start
echo "Waiting for services to start..."
sleep 45

# Show container status
echo "=== Container Status ==="
docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

echo ""
echo "=== Application URLs ==="
echo "Frontend:    http://$PUBLIC_IP"
echo "Backend:     http://$PUBLIC_IP:8000"
echo "Backend API: http://$PUBLIC_IP:8000/docs"  
echo "Temporal UI: http://$PUBLIC_IP:8083"

# Test backend health
echo ""
echo "=== Testing Backend ==="
if curl -f -s http://localhost:8000/health >/dev/null; then
    echo "✅ Backend is healthy"
else
    echo "⚠️ Backend health check failed - may still be starting"
fi

REMOTE_SCRIPT

echo ""
echo "✅ Deployment complete!"
echo "🌐 Access your app at: http://$INSTANCE_IP"