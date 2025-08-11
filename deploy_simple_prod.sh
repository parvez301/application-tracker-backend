#!/bin/bash
set -e

# Configuration - Using PROD branch only
INSTANCE_IP="13.201.95.214"
SSH_KEY_PATH="/Users/parvezalam/.ssh/postfix_ssh.pem"
EC2_USER="ubuntu"
BRANCH="prod"

echo "=== Simple PROD Deployment to $INSTANCE_IP ==="
echo "Branch: $BRANCH"

# Create deployment package from prod branch
echo "[1/3] Creating deployment package from $BRANCH branch..."
rm -f deployment.tar.gz
tar -czf deployment.tar.gz \
    --exclude='.git' \
    --exclude='node_modules' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.env' \
    --exclude='deployment.log' \
    --exclude='terraform' \
    backend/ frontend/ workflows/ docker-compose.yml

# Upload and setup
echo "[2/3] Uploading and setting up..."
scp -i "$SSH_KEY_PATH" deployment.tar.gz "$EC2_USER@$INSTANCE_IP:/tmp/"

ssh -i "$SSH_KEY_PATH" "$EC2_USER@$INSTANCE_IP" << 'SETUP_SCRIPT'
# Simple setup - skip most checks
cd /opt/job-tracker 2>/dev/null || sudo mkdir -p /opt/job-tracker
sudo chown ubuntu:ubuntu /opt/job-tracker
cd /opt/job-tracker

# Extract code
tar -xzf /tmp/deployment.tar.gz
rm /tmp/deployment.tar.gz

# Get public IP and update configuration
PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 || echo "43.205.206.36")
echo "Using public IP: $PUBLIC_IP"

# Update docker-compose.yml with public IP
sed -i "s|http://localhost:8000/api/v1|http://$PUBLIC_IP:8000/api/v1|g" docker-compose.yml
sed -i "s|TEMPORAL_CORS_ORIGINS=http://localhost:3000|TEMPORAL_CORS_ORIGINS=http://$PUBLIC_IP:3000|g" docker-compose.yml

echo "Setup complete!"
SETUP_SCRIPT

# Deploy application - simplified
echo "[3/3] Starting application..."
ssh -i "$SSH_KEY_PATH" "$EC2_USER@$INSTANCE_IP" << 'DEPLOY_SCRIPT'
cd /opt/job-tracker

# Stop existing containers (ignore errors)
docker-compose down 2>/dev/null || true

# Start application
echo "Starting application stack..."
docker-compose up -d --build

# Quick status check
sleep 15
echo "=== Container Status ==="
docker ps --format 'table {{.Names}}\t{{.Status}}'

PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 || echo "43.205.206.36")
echo ""
echo "=== Application URLs ==="
echo "Frontend:    http://$PUBLIC_IP:3000"
echo "Backend:     http://$PUBLIC_IP:8000"
echo "Temporal UI: http://$PUBLIC_IP:8083"
DEPLOY_SCRIPT

echo ""
echo "✅ PROD Deployment complete!"
echo "🌐 Access your app at: http://$INSTANCE_IP:3000"