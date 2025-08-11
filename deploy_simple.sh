#!/bin/bash
set -e

# Configuration - Using PROD branch only
INSTANCE_IP="43.205.206.36"
SSH_KEY_PATH="/Users/parvezalam/.ssh/postfix_ssh.pem"
EC2_USER="ubuntu"
BRANCH="prod"

echo "=== Simple Deployment to $INSTANCE_IP ==="
echo "Branch: $BRANCH"

# Create deployment package
echo "[1/4] Creating deployment package..."
rm -f deployment.tar.gz
tar -czf deployment.tar.gz \
    --exclude='.git' \
    --exclude='node_modules' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.env' \
    --exclude='deployment.log' \
    backend/ frontend/ workflows/ docker-compose.yml

# Upload code
echo "[2/4] Uploading code..."
scp -i "$SSH_KEY_PATH" deployment.tar.gz "$EC2_USER@$INSTANCE_IP:/tmp/"

# Setup environment
echo "[3/4] Setting up environment..."
ssh -i "$SSH_KEY_PATH" "$EC2_USER@$INSTANCE_IP" << 'SETUP_SCRIPT'
# Update system
sudo apt update

# Install Docker if not present
if ! command -v docker >/dev/null; then
    echo "Installing Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker ubuntu
    sudo systemctl enable docker
    sudo systemctl start docker
fi

# Install Docker Compose if not present
if ! command -v docker-compose >/dev/null; then
    echo "Installing Docker Compose..."
    sudo curl -L "https://github.com/docker/compose/releases/download/v2.24.7/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
fi

# Create project directory
sudo mkdir -p /opt/job-tracker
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

# Deploy application
echo "[4/4] Starting application..."
ssh -i "$SSH_KEY_PATH" "$EC2_USER@$INSTANCE_IP" << 'DEPLOY_SCRIPT'
cd /opt/job-tracker

# Stop existing containers
docker-compose down 2>/dev/null || true

# Start fresh
echo "Starting application stack..."
docker-compose up -d --build

# Wait and show status
sleep 20
echo "=== Container Status ==="
docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 || echo "43.205.206.36")
echo ""
echo "=== Application URLs ==="
echo "Frontend:    http://$PUBLIC_IP:3000"
echo "Backend:     http://$PUBLIC_IP:8000"
echo "Temporal UI: http://$PUBLIC_IP:8083"
DEPLOY_SCRIPT

echo ""
echo "✅ Deployment complete!"
echo "🌐 Access your app at: http://$INSTANCE_IP:3000"