# Job Application Tracker with Enhanced Reminder System

A **comprehensive job application tracker** with AI-powered cover letter generation and automated reminder system. Built with React, FastAPI, MongoDB, Temporal.io, and Mailgun for reliable workflow orchestration and intelligent notifications.

## Features

### Core Application Management
- **Simple Application Tracking** - Add, view, edit, and manage job applications
- **AI Cover Letter Generation** - Automatically generates personalized cover letters using Google Gemini
- **Status Management** - Track application progress through different stages
- **Clean, Minimalistic UI** - Focus on functionality without unnecessary complexity

### Enhanced Reminder System
- **Smart Email Reminders** - Automated notifications at 30, 14, and 7 days before deadlines
- **Grace Period Management** - Configurable grace period after deadline with follow-up reminders
- **Auto-Archiving** - Automatically archive inactive applications after extended periods
- **Personalized Templates** - Professional email templates with application-specific details
- **Delivery Tracking** - Monitor email delivery status and history
- **User Preferences** - Customizable reminder intervals and notification settings

### Advanced Workflow Orchestration
- **Enhanced Temporal Workflows** - Multi-phase reminder processing with state management
- **Bulk Processing** - Scheduled batch processing for reminders and archiving
- **Failure Recovery** - Robust error handling and retry mechanisms
- **Real-time Monitoring** - Temporal UI integration for workflow visibility

## Tech Stack

- **Frontend**: React.js, Tailwind CSS, React Router
- **Backend**: FastAPI, Python, SOLID Architecture
- **Database**: MongoDB with Beanie ODM
- **Workflows**: Temporal.io with Enhanced Workflow Engine
- **AI**: Google Gemini API
- **Email Service**: Mailgun API
- **Containerization**: Docker & Docker Compose
- **Architecture**: Clean Architecture with Dependency Injection

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Google Gemini API Key
- Mailgun Account (for reminder emails)

### Setup
1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd application_tracker
   ```

2. **Set environment variables**
   ```bash
   # Copy environment template
   cp .env.example .env
   
   # Edit .env file with your credentials:
   export GEMINI_API_KEY="your-gemini-api-key-here"
   export MAILGUN_API_KEY="your-mailgun-api-key-here" 
   export MAILGUN_DOMAIN="your-domain.mailgun.org"
   export MAILGUN_FROM_EMAIL="noreply@your-domain.com"
   ```

3. **Start the application**
   ```bash
   docker-compose up -d
   ```

4. **Access the application**
   - Frontend: http://localhost:3001
   - Backend API: http://localhost:8000/docs
   - Temporal UI: http://localhost:8083
   - MongoDB Admin: http://localhost:8081

5. **Test the system** (optional)
   ```bash
   cd backend
   ./run_tests.sh
   ```

## Usage

### Adding Applications with Reminders
1. Click **"New Application"** 
2. Fill in company, role, job description, and resume content
3. **Enter your email address** (required for reminders)
4. Set application deadline (defaults to 4 weeks)
5. AI automatically generates a personalized cover letter
6. Reminder system automatically schedules notifications

### Managing Applications
- **Dashboard**: Overview with stats including reminder counts
- **Applications List**: Table view showing deadline status and reminder history
- **Edit/View**: Update application details, reminder preferences, or view cover letters
- **Reminder Management**: Track sent reminders and customize notification preferences

### Reminder System Features
- **Automatic Scheduling**: Reminders sent at 30, 14, and 7 days before deadline
- **Grace Period**: 7-day grace period after deadline with follow-up suggestions
- **Smart Archiving**: Auto-archive inactive applications after 90 days
- **Email Templates**: Professional, personalized reminder emails
- **Status Awareness**: Only sends reminders for active applications

## Enhanced Architecture

```
+-------------+    +--------------+    +-------------+
|   React     |--->|   FastAPI    |--->|   MongoDB   |
|  Frontend   |    |   Backend    |    |  Database   |
+-------------+    +--------------+    +-------------+
                           |
                           v
                   +--------------+    +-------------+
                   |  Enhanced    |--->|   Gemini    |
                   |  Temporal    |    |     AI      |
                   |   Worker     |    +-------------+
                   +--------------+
                           |
                           v
                   +--------------+    +-------------+
                   |   Reminder   |--->|   Mailgun   |
                   |   Service    |    |    API      |
                   +--------------+    +-------------+
```

### Key Components

- **Enhanced Temporal Worker**: Multi-phase workflows with reminder scheduling
- **Reminder Service**: Smart notification system with grace period handling  
- **Email Service**: Mailgun integration with professional templates
- **Clean Architecture**: SOLID principles with dependency injection
- **Bulk Processing**: Scheduled batch operations for scalability

## Services

| Service | Port | Description |
|---------|------|-------------|
| Frontend | 3001 | React application with reminder UI |
| Backend | 8000 | FastAPI REST API with reminder endpoints |
| MongoDB | 27017 | Database with reminder schema |
| Enhanced Worker | - | Temporal worker with reminder workflows |
| Scheduler | - | Bulk processing scheduler (runs once) |
| Temporal | 7233 | Workflow engine |
| Temporal UI | 8083 | Workflow dashboard |
| MongoDB Admin | 8081 | Database admin panel |

## Environment Variables

```env
# AI Service
GEMINI_API_KEY=your-gemini-api-key

# Database
MONGODB_URL=mongodb://admin:password@mongodb:27017/jobtracker?authSource=admin

# Workflow Engine
TEMPORAL_HOST=temporal:7233

# Email Service (Required for Reminders)
MAILGUN_API_KEY=your-mailgun-api-key
MAILGUN_DOMAIN=your-domain.mailgun.org
MAILGUN_FROM_EMAIL=noreply@your-domain.com
```

## API Endpoints

### Application Management
- `GET /api/v1/applications/` - List applications with reminder data
- `POST /api/v1/applications/` - Create application (triggers enhanced workflow)
- `GET /api/v1/applications/{id}` - Get application with reminder history
- `PUT /api/v1/applications/{id}` - Update application
- `DELETE /api/v1/applications/{id}` - Delete application and cancel reminders

### Reminder System
- `GET /api/v1/reminders/stats` - Get comprehensive application statistics
- `GET /api/v1/reminders/{id}/history` - Get reminder history for application
- `POST /api/v1/reminders/{id}/send` - Send specific reminder manually
- `POST /api/v1/reminders/bulk-send` - Process all due reminders
- `POST /api/v1/reminders/bulk-archive` - Archive multiple applications
- `GET /api/v1/reminders/due` - Get applications with due reminders
- `GET /api/v1/reminders/overdue` - Get overdue applications
- `PUT /api/v1/reminders/{id}/preferences` - Update reminder preferences
- `DELETE /api/v1/reminders/{id}/cancel` - Cancel all reminders

## Enhanced Workflow Reliability

**Temporal.io ensures**:
- AI cover letter generation never fails
- Reminder emails are never missed
- Automatic retries on API failures (Mailgun, Gemini)
- Persistent workflow state across restarts
- Graceful error handling and recovery
- Scheduled bulk processing runs reliably
- Grace period and archiving workflows are fault-tolerant

**Reminder System Guarantees**:
- Emails are tracked and retried on failure
- Deadline reminders are never missed
- Workflows recover from service interruptions
- Complete audit trail of all notifications
- Escalation paths for persistent failures

## Design Philosophy

**Simple & Minimalistic**:
- Clean, functional interface
- No unnecessary animations
- Focus on core functionality
- Responsive design
- REST API only (no WebSockets)

## Development

### Local Development
```bash
# Backend only
cd backend && uvicorn app.main:app --reload

# Frontend only  
cd frontend && npm start

# Temporal worker only
cd workflows && python worker.py
```

### Database Access
```bash
# MongoDB shell
docker exec -it application_tracker-mongodb-1 mongosh -u admin -p password jobtracker
```

### Testing the System
```bash
# Run comprehensive test suite
cd backend
./run_tests.sh

# Run specific test categories
pytest tests/unit/ -v          # Unit tests only
pytest tests/integration/ -v   # Integration tests only
pytest --cov=app              # With coverage report
```

### Monitoring Workflows
- **Temporal UI**: Visit http://localhost:8083 to monitor all workflows
- **Check Worker Status**: `docker logs application_tracker-worker-1`
- **View Scheduler Logs**: `docker logs application_tracker-scheduler-1`

## Advanced Configuration

### Customizing Reminder Intervals
Edit application-specific reminder preferences via API:
```json
{
  "email_enabled": true,
  "reminder_intervals": [30, 14, 7, 1],
  "grace_period_days": 10,
  "auto_archive_after_days": 120,
  "follow_up_enabled": true,
  "follow_up_intervals": [7, 14, 21]
}
```

### Bulk Processing Schedule
Modify `workflows/bulk_scheduler.py` to adjust:
- Hourly reminder processing: `"0 * * * *"` (every hour)
- Daily cleanup: `"0 2 * * *"` (2 AM daily)

### Email Template Customization
Templates are in `backend/app/services/mailgun_service.py`:
- Deadline reminders
- Grace period notifications  
- Auto-archive warnings
- Follow-up suggestions

## Troubleshooting

### Common Issues

**Reminder emails not sending:**
1. Verify Mailgun credentials in `.env`
2. Check Mailgun domain verification
3. Review worker logs: `docker logs application_tracker-worker-1`

**Workflows not starting:**
1. Ensure Temporal is running: `docker ps | grep temporal`
2. Check worker connection: `docker logs application_tracker-worker-1`
3. Verify MongoDB connectivity

**Frontend not showing reminder data:**
1. Check API connectivity: `curl http://localhost:8000/api/v1/reminders/stats`
2. Verify user_email field is being sent in POST requests
3. Check browser console for JavaScript errors

**Database schema issues:**
```bash
# Reset database (WARNING: deletes all data)
docker-compose down -v
docker-compose up -d
```

### Email Delivery Testing
```bash
# Test Mailgun connectivity
curl -s --user 'api:YOUR_API_KEY' \
  https://api.mailgun.net/v3/YOUR_DOMAIN/messages \
  -F from='test@YOUR_DOMAIN' \
  -F to='you@example.com' \
  -F subject='Test' \
  -F text='Testing Mailgun'
```

## License

This project is open source and available under the [MIT License](LICENSE).

---

**Built with care for simple, effective job application tracking**