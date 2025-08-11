# Job Application Tracker

A full-stack application for managing job applications with AI-powered cover letter generation, automated reminder system, and workflow orchestration using Temporal.

## 🌐 Live Demo

- **Application**: http://13.201.95.214
- **API Documentation**: http://13.201.95.214:8000/docs
- **Temporal UI**: http://13.201.95.214:8083

> **Note**: Demo is running on AWS EC2 with all services containerized using Docker Compose.

## 🏗️ Architecture

- **Frontend**: React 18.2 with Tailwind CSS
- **Backend**: FastAPI with MongoDB
- **Workflow Engine**: Temporal.io for reminder orchestration
- **Email Service**: Mailgun integration
- **AI Service**: Google Gemini for cover letter generation
- **Deployment**: Docker + AWS EC2 with Terraform

## 🚀 Features

- **Application Management**: CRUD operations for job applications
- **AI Integration**: Automated cover letter generation using Google Gemini
- **Reminder System**: Multi-phase email reminders (30, 14, 7, 1 day before deadline)
- **Workflow Orchestration**: Temporal.io workflows for reliable background processing
- **Bulk Operations**: Automated daily processing of reminders and archiving
- **Modern UI**: Clean, responsive interface with real-time updates

## 📋 Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)
- AWS CLI configured (for deployment)
- Terraform 1.6+ (for deployment)

## 🔧 Local Development Setup

### 1. Clone and Setup Environment

```bash
git clone <repository-url>
cd application_tracker
```

### 2. Development Environment

For local development, you'll need to run the services individually or create your own docker-compose.yml file based on the production configuration in `docker-compose.prod.yml`.

The production deployment uses:
- **Frontend**: React application with Nginx
- **Backend**: FastAPI application
- **Worker**: Temporal workflow worker
- **MongoDB**: Database
- **Temporal**: Workflow engine with UI

## 🌐 Production Deployment

### Option 1: AWS Deployment with Terraform

#### Prerequisites
1. AWS CLI configured with appropriate permissions
2. SSH key pair generated
3. Domain name (optional, for custom domain)

#### Step 1: Configure Variables
```bash
cd terraform
cp staging.tfvars your-environment.tfvars
# Edit the tfvars file with your configuration
```

#### Step 2: Deploy Infrastructure
```bash
# Initialize Terraform
terraform init

# Review the deployment plan
terraform plan -var-file="your-environment.tfvars"

# Apply the infrastructure
terraform apply -var-file="your-environment.tfvars"
```

#### Step 3: Configure Secrets
Set the following secrets in your CI/CD environment or pass as variables:
- `TF_VAR_mongodb_password`
- `TF_VAR_gemini_api_key`
- `TF_VAR_mailgun_api_key`
- `TF_VAR_secret_key`

### Option 2: GitHub Actions CI/CD

#### Prerequisites
1. Fork this repository
2. Configure GitHub Secrets:
   ```
   AWS_ACCESS_KEY_ID
   AWS_SECRET_ACCESS_KEY
   MONGODB_PASSWORD_STAGING
   MONGODB_PASSWORD_PRODUCTION
   GEMINI_API_KEY
   MAILGUN_API_KEY
   SECRET_KEY_STAGING
   SECRET_KEY_PRODUCTION
   REACT_APP_API_URL
   ```

#### Deployment Process
1. **Push to `develop`**: Triggers staging deployment
2. **Push to `main`**: Triggers production deployment
3. **Pull Requests**: Runs tests and builds

### Option 3: Manual Docker Deployment

```bash
# Build and run production stack
docker-compose -f docker-compose.prod.yml up -d --build

# Monitor logs
docker-compose -f docker-compose.prod.yml logs -f
```

> **Note**: The repository now contains only the production deployment files. The development setup has been streamlined.

## 🔐 Security Configuration

### Environment Variables
All sensitive data should be passed via environment variables:

```bash
# Required for production
MONGODB_PASSWORD=<secure-password>
GEMINI_API_KEY=<your-gemini-key>
MAILGUN_API_KEY=<your-mailgun-key>
SECRET_KEY=<long-secure-jwt-key>

# Optional configurations
ACCESS_TOKEN_EXPIRE_MINUTES=60
ENVIRONMENT=production
```

### AWS Security Groups
The Terraform configuration creates security groups with:
- **Web Access**: Ports 80, 443 (HTTPS recommended for production)
- **SSH Access**: Port 22 (restrict to your IP range)
- **Application Ports**: 3000, 8000, 8083, 7233 (internal access only)

## 📊 Monitoring and Logging

### Application Logs
```bash
# View backend logs
docker-compose -f docker-compose.prod.yml logs -f backend

# View worker logs
docker-compose -f docker-compose.prod.yml logs -f worker

# View all service logs
docker-compose -f docker-compose.prod.yml logs -f
```

### Temporal Monitoring
Access the Temporal UI at `http://<your-instance>:8083` to monitor:
- Workflow executions
- Activity status
- Error tracking
- Performance metrics

### Database Monitoring
Access MongoDB Express at `http://<your-instance>:8081` (development only)

## 🔄 Workflow System

### Reminder Workflows
- **30-day reminder**: Initial application deadline notification
- **14-day reminder**: Follow-up reminder
- **7-day reminder**: Week before deadline
- **1-day reminder**: Final deadline reminder
- **Grace period**: 7-day grace period after deadline
- **Auto-archive**: Archive applications after extended inactivity

### Bulk Processing
- **Hourly Processing**: Automated reminder checks
- **Daily Archiving**: Clean up expired applications
- **Error Handling**: Retry policies with exponential backoff

## 🧪 Testing

### Run Tests Locally
```bash
# Frontend tests
cd frontend
npm test

# Backend tests (if test files exist)
cd backend
pytest
```

### Test Coverage
The CI pipeline runs comprehensive tests including:
- Frontend component tests
- API endpoint tests
- Database integration tests
- Workflow tests

## 🛠️ Development Guidelines

### Code Style
- **Backend**: Follow PEP 8 for Python
- **Frontend**: ESLint configuration for consistent JavaScript/React style
- **Docker**: Multi-stage builds for production optimization

### Commit Convention
```
feat: add new feature
fix: bug fix
docs: documentation changes
style: formatting changes
refactor: code refactoring
test: adding tests
chore: maintenance tasks
```

## 📁 Project Structure

```
application_tracker/
├── backend/                 # FastAPI application
│   ├── app/
│   │   ├── routers/        # API routes
│   │   ├── models/         # Database models
│   │   ├── services/       # Business logic
│   │   ├── repositories/   # Data access layer
│   │   └── core/           # Configuration and utilities
│   └── Dockerfile          # Backend container
├── frontend/               # React application
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── services/       # API client
│   │   └── context/        # React contexts
│   ├── Dockerfile          # Frontend container
│   └── nginx.conf          # Nginx configuration
├── workflows/              # Temporal workflows
│   ├── activities.py       # Temporal activities
│   ├── workflow.py         # Workflow definitions
│   ├── worker.py          # Worker process
│   └── Dockerfile          # Worker container
├── terraform/              # Infrastructure as Code
│   ├── main.tf            # Main Terraform configuration
│   ├── variables.tf       # Variable definitions
│   └── *.tfvars          # Environment-specific variables
├── .github/workflows/      # CI/CD pipelines
└── docker-compose.prod.yml # Production container orchestration
```

## 🆘 Troubleshooting

### Common Issues

#### MongoDB Connection Issues
```bash
# Check MongoDB container
docker-compose -f docker-compose.prod.yml logs mongodb

# Verify connection string
echo $MONGODB_URL
```

#### Temporal Worker Issues
```bash
# Check worker logs
docker-compose -f docker-compose.prod.yml logs worker

# Verify Temporal server
curl http://localhost:7233/health
```

#### Frontend Build Issues
```bash
# Clear npm cache
npm cache clean --force

# Rebuild node_modules
rm -rf node_modules package-lock.json
npm install
```

#### Email Delivery Issues
- Verify Mailgun credentials
- Check recipient authorization (sandbox domains)
- Monitor Mailgun logs in dashboard

### Performance Optimization
- Use production Docker builds
- Enable gzip compression in Nginx
- Configure proper database indexes
- Monitor resource usage with `docker stats`

## 📞 Support

For issues and questions:
1. Check the troubleshooting section above
2. Review application logs
3. Check Temporal UI for workflow issues
4. Create an issue in the repository

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Built with ❤️ using FastAPI, React, and Temporal.io**

🚀 **Deployment Status**: GitHub Actions CI/CD configured and ready!