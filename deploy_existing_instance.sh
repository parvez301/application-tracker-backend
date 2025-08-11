#!/bin/bash
set -euo pipefail

# Configuration
INSTANCE_IP="43.205.206.36"
SSH_KEY_PATH="/Users/parvezalam/.ssh/postfix_ssh.pem"
EC2_USER="ubuntu"  # Ubuntu instances use 'ubuntu' user
PROJECT_NAME="job-tracker"

LOG_FILE="deployment.log"
exec > >(tee -a $LOG_FILE | logger -t deployment -s 2>/dev/console) 2>&1

echo "=== Job Tracker Deployment on Existing Instance ==="
echo "Instance: $INSTANCE_IP"
echo "Time: $(date)"

# Test SSH connection
echo "[1/5] Testing SSH connection..."
if ! ssh -i "$SSH_KEY_PATH" -o ConnectTimeout=10 -o StrictHostKeyChecking=no "$EC2_USER@$INSTANCE_IP" "echo 'SSH connection successful'"; then
    echo "ERROR: Cannot connect to instance. Check:"
    echo "1. SSH key path: $SSH_KEY_PATH"
    echo "2. Security group allows SSH (port 22)"
    echo "3. Instance is running"
    exit 1
fi

# Create deployment package
echo "[2/5] Creating deployment package..."
rm -f deployment.tar.gz
tar --exclude-from=.gitignore --exclude='.git' --exclude='node_modules' --exclude='__pycache__' \
    -czf deployment.tar.gz \
    backend/ frontend/ workflows/ docker-compose.yml .dockerignore

# Upload code to instance
echo "[3/5] Uploading code to instance..."
scp -i "$SSH_KEY_PATH" deployment.tar.gz "$EC2_USER@$INSTANCE_IP:/tmp/"

# Create Ubuntu-specific installation script
cat > /tmp/ubuntu_setup.sh << 'UBUNTU_SCRIPT'
#!/bin/bash
set -euo pipefail

echo "=== Setting up Ubuntu instance ==="

# Update system
sudo apt update
sudo apt upgrade -y

# Install Docker
if ! command -v docker >/dev/null 2>&1; then
    echo "Installing Docker..."
    sudo apt install -y apt-transport-https ca-certificates curl software-properties-common
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
    sudo apt update
    sudo apt install -y docker-ce docker-ce-cli containerd.io
    sudo systemctl enable docker
    sudo systemctl start docker
    sudo usermod -aG docker ubuntu
fi

# Install Docker Compose
if ! command -v docker-compose >/dev/null 2>&1; then
    echo "Installing Docker Compose..."
    sudo curl -L "https://github.com/docker/compose/releases/download/v2.24.7/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
fi

# Install Git
sudo apt install -y git curl

# Set up project directory
PROJECT_DIR="/opt/job-tracker"
sudo mkdir -p $PROJECT_DIR
sudo chown ubuntu:ubuntu $PROJECT_DIR
cd $PROJECT_DIR

# Extract deployment package
if [ -f /tmp/deployment.tar.gz ]; then
    echo "Extracting deployment package..."
    tar -xzf /tmp/deployment.tar.gz
    rm /tmp/deployment.tar.gz
fi

# Get public IP for configuration
PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 || echo "43.205.206.36")
echo "Configuring with public IP: $PUBLIC_IP"

# Update docker-compose.yml with public IP
if [ -f docker-compose.yml ]; then
    sed -i "s|http://localhost:8000/api/v1|http://$PUBLIC_IP:8000/api/v1|g" docker-compose.yml
    sed -i "s|TEMPORAL_CORS_ORIGINS=http://localhost:3000|TEMPORAL_CORS_ORIGINS=http://$PUBLIC_IP:3000|g" docker-compose.yml
fi

echo "Setup complete!"
UBUNTU_SCRIPT

# Upload and run setup script
echo "[4/5] Setting up Ubuntu instance..."
scp -i "$SSH_KEY_PATH" /tmp/ubuntu_setup.sh "$EC2_USER@$INSTANCE_IP:/tmp/"
ssh -i "$SSH_KEY_PATH" "$EC2_USER@$INSTANCE_IP" "chmod +x /tmp/ubuntu_setup.sh && /tmp/ubuntu_setup.sh"

# Deploy application
echo "[5/5] Deploying application..."
ssh -i "$SSH_KEY_PATH" "$EC2_USER@$INSTANCE_IP" << 'DEPLOY_SCRIPT'
cd /opt/job-tracker

# Stop any existing containers
docker-compose down || true

# Start the application stack
echo "Starting application stack..."
docker-compose up -d --build

# Wait for services to be ready
echo "Waiting for services to start..."
sleep 30

# Show status
echo "=== Deployment Status ==="
docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4 || echo "43.205.206.36")
echo ""
echo "=== Application URLs ==="
echo "Frontend:    http://$PUBLIC_IP:3000"
echo "Backend API: http://$PUBLIC_IP:8000"
echo "Temporal UI: http://$PUBLIC_IP:8083"
echo "MongoDB:     $PUBLIC_IP:27017"
echo ""
echo "=== Health Check ==="
curl -f "http://localhost:8000/health" && echo "✅ Backend is healthy" || echo "❌ Backend not responding"
DEPLOY_SCRIPT

echo ""
echo "=== Deployment Complete ==="
echo "✅ Application deployed successfully!"
echo ""
echo "📱 Access your application:"
echo "   Frontend:    http://$INSTANCE_IP:3000"
echo "   Backend API: http://$INSTANCE_IP:8000"
echo "   Temporal UI: http://$INSTANCE_IP:8083"
echo ""
echo "🔧 Manage your deployment:"
echo "   SSH: ssh -i $SSH_KEY_PATH $EC2_USER@$INSTANCE_IP"
echo "   Logs: ssh -i $SSH_KEY_PATH $EC2_USER@$INSTANCE_IP 'cd /opt/job-tracker && docker-compose logs -f'"
echo "   Restart: ssh -i $SSH_KEY_PATH $EC2_USER@$INSTANCE_IP 'cd /opt/job-tracker && docker-compose restart'"

# Clean up
rm -f /tmp/ubuntu_setup.sh deployment.tar.gz

echo "Deployment log saved to: $LOG_FILE"