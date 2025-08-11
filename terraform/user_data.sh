#!/bin/bash
set -euo pipefail

PROJECT_NAME="${project_name}"
REPO_URL="${repo_url}"
BRANCH="${branch}"

LOG_FILE=/var/log/user-data.log
exec > >(tee -a $${LOG_FILE} | logger -t user-data -s 2>/dev/console) 2>&1

echo "[Init] Updating system packages"
amazon-linux-extras install docker -y || yum install -y docker
systemctl enable docker
systemctl start docker

# Install docker-compose v2 (compose plugin)
if ! command -v docker-compose >/dev/null 2>&1; then
  echo "[Init] Installing docker-compose"
  curl -L "https://github.com/docker/compose/releases/download/v2.24.7/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
  chmod +x /usr/local/bin/docker-compose
fi

# Install git
yum install -y git

mkdir -p /opt/$${PROJECT_NAME}
cd /opt/$${PROJECT_NAME}

if [ -n "$${REPO_URL}" ]; then
  echo "[Init] Cloning repo $${REPO_URL} (branch: $${BRANCH})"
  git clone --depth 1 -b "$${BRANCH}" "$${REPO_URL}" src || true
  cd src
else
  echo "[Init] Creating docker-compose.yml from template"
fi

# Create docker-compose.yml if not present
if [ ! -f docker-compose.yml ]; then
  cat > docker-compose.yml <<'YAML'
services:
  mongodb:
    image: mongo:7
    environment:
      MONGO_INITDB_DATABASE: jobtracker
      MONGO_INITDB_ROOT_USERNAME: admin
      MONGO_INITDB_ROOT_PASSWORD: password
    volumes:
      - mongodb_data:/data/db
    ports:
      - "27017:27017"
    networks: [app-network]

  temporal-postgresql:
    image: postgres:12
    environment:
      POSTGRES_PASSWORD: temporal
      POSTGRES_USER: temporal
      POSTGRES_DB: temporal
    volumes:
      - temporal_pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U temporal"]
      interval: 5s
      timeout: 5s
      retries: 10
    networks: [app-network]

  temporal:
    image: temporalio/auto-setup:1.23.0
    depends_on:
      temporal-postgresql:
        condition: service_healthy
    environment:
      - DB=postgres12
      - DB_PORT=5432
      - POSTGRES_USER=temporal
      - POSTGRES_PWD=temporal
      - POSTGRES_SEEDS=temporal-postgresql
      - TEMPORAL_ADDRESS=temporal:7233
      - TEMPORAL_CLI_ADDRESS=temporal:7233
    ports:
      - "7233:7233"
    networks: [app-network]

  temporal-ui:
    image: temporalio/ui:2.17.2
    depends_on: [temporal]
    environment:
      - TEMPORAL_ADDRESS=temporal:7233
      - TEMPORAL_CORS_ORIGINS=http://localhost:3000
    ports:
      - "8083:8080"
    networks: [app-network]

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - MONGODB_URL=mongodb://admin:password@mongodb:27017/jobtracker?authSource=admin
      - TEMPORAL_HOST=temporal:7233
    depends_on: [mongodb, temporal]
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000
    networks: [app-network]

  worker:
    build:
      context: ./workflows
      dockerfile: Dockerfile
    environment:
      - MONGODB_URL=mongodb://admin:password@mongodb:27017/jobtracker?authSource=admin
      - TEMPORAL_HOST=temporal:7233
      - PYTHONPATH=/app
    depends_on: [mongodb, temporal]
    command: python worker.py
    networks: [app-network]

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
      args:
        REACT_APP_API_URL: http://localhost:8000/api/v1
    ports:
      - "3000:3000"
    environment:
      - REACT_APP_API_URL=http://localhost:8000/api/v1
    depends_on: [backend]
    networks: [app-network]

volumes:
  mongodb_data:
  temporal_pgdata:

networks:
  app-network:
    driver: bridge
YAML
fi

# Get public IP and update configuration
echo "[Init] Getting public IP for frontend configuration"
PUBLIC_IP=$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)
echo "Public IP: $PUBLIC_IP"

# Update docker-compose.yml with actual public IP
sed -i "s|http://localhost:8000/api/v1|http://$PUBLIC_IP:8000/api/v1|g" docker-compose.yml

# Start stack
echo "[Init] Starting docker-compose stack with public IP: $PUBLIC_IP"
docker-compose up -d --build

echo "[Init] Done. Services:"
docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

echo "[Init] Application URLs:"
echo "  Frontend: http://$PUBLIC_IP:3000"
echo "  Backend: http://$PUBLIC_IP:8000"
echo "  Temporal UI: http://$PUBLIC_IP:8083"