from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
from app.models.job_application import JobApplication, ApplicationStatus


class ReminderType(str, Enum):
    DEADLINE_30_DAYS = "deadline_30_days"
    DEADLINE_14_DAYS = "deadline_14_days" 
    DEADLINE_7_DAYS = "deadline_7_days"
    DEADLINE_1_DAY = "deadline_1_day"
    GRACE_PERIOD_START = "grace_period_start"
    AUTO_ARCHIVE_WARNING = "auto_archive_warning"
    FOLLOW_UP = "follow_up"


class EmailTemplate(str, Enum):
    DEADLINE_REMINDER = "deadline_reminder"
    GRACE_PERIOD_NOTIFICATION = "grace_period_notification"
    AUTO_ARCHIVE_WARNING = "auto_archive_warning"
    FOLLOW_UP_REMINDER = "follow_up_reminder"


class IJobApplicationRepository(ABC):
    """Repository interface for job application data access"""
    
    @abstractmethod
    async def create(self, application: JobApplication) -> JobApplication:
        """Create a new job application"""
        pass
    
    @abstractmethod
    async def get_by_id(self, application_id: str) -> Optional[JobApplication]:
        """Get application by ID"""
        pass
    
    @abstractmethod
    async def get_by_workflow_id(self, workflow_id: str) -> Optional[JobApplication]:
        """Get application by workflow ID"""
        pass
    
    @abstractmethod
    async def update(self, application: JobApplication) -> JobApplication:
        """Update an existing application"""
        pass
    
    @abstractmethod
    async def delete(self, application_id: str) -> bool:
        """Delete an application"""
        pass
    
    @abstractmethod
    async def list_applications(
        self, 
        skip: int = 0, 
        limit: int = 100,
        status_filter: Optional[str] = None,
        company_search: Optional[str] = None,
        archived: Optional[bool] = None
    ) -> tuple[List[JobApplication], int]:
        """List applications with pagination and filtering"""
        pass
    
    @abstractmethod
    async def update_status(self, application_id: str, new_status: str) -> Optional[JobApplication]:
        """Update application status"""
        pass
    
    @abstractmethod
    async def archive(self, application_id: str) -> Optional[JobApplication]:
        """Archive an application"""
        pass


class ICoverLetterService(ABC):
    """Service interface for cover letter generation"""
    
    @abstractmethod
    async def generate_cover_letter(
        self, 
        company: str, 
        role: str, 
        job_description: str, 
        resume_content: str
    ) -> str:
        """Generate a cover letter"""
        pass
    
    @abstractmethod
    async def regenerate_cover_letter(
        self, 
        company: str, 
        role: str, 
        job_description: str, 
        resume_content: str
    ) -> str:
        """Regenerate a cover letter"""
        pass


class IWorkflowService(ABC):
    """Service interface for workflow management"""
    
    @abstractmethod
    async def start_application_workflow(self, application_data: Dict[str, Any]) -> str:
        """Start a new application workflow"""
        pass
    
    @abstractmethod
    async def signal_status_update(self, workflow_id: str, new_status: str) -> None:
        """Send status update signal to workflow"""
        pass
    
    @abstractmethod
    async def query_workflow_status(self, workflow_id: str) -> Dict[str, Any]:
        """Query workflow status"""
        pass
    
    @abstractmethod
    async def terminate_workflow(self, workflow_id: str, reason: str) -> None:
        """Terminate a workflow"""
        pass


class IDatabaseConnection(ABC):
    """Database connection interface"""
    
    @abstractmethod
    async def connect(self) -> None:
        """Connect to database"""
        pass
    
    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect from database"""
        pass
    
    @abstractmethod
    async def is_connected(self) -> bool:
        """Check if connected"""
        pass


class IEmailService(ABC):
    """Service interface for email operations"""
    
    @abstractmethod
    async def send_reminder_email(
        self, 
        to_email: str,
        subject: str,
        template_name: EmailTemplate,
        template_data: Dict[str, Any]
    ) -> bool:
        """Send a reminder email using a template"""
        pass
    
    @abstractmethod
    async def send_plain_email(
        self,
        to_email: str,
        subject: str,
        content: str,
        content_type: str = "text/plain"
    ) -> bool:
        """Send a plain email"""
        pass
    
    @abstractmethod
    async def verify_email_delivery(self, message_id: str) -> Dict[str, Any]:
        """Verify if email was delivered successfully"""
        pass


class IReminderService(ABC):
    """Service interface for reminder management"""
    
    @abstractmethod
    async def schedule_reminders(self, application: JobApplication) -> None:
        """Schedule all reminders for an application"""
        pass
    
    @abstractmethod
    async def send_reminder(
        self, 
        application_id: str, 
        reminder_type: ReminderType
    ) -> bool:
        """Send a specific reminder"""
        pass
    
    @abstractmethod
    async def get_reminder_history(self, application_id: str) -> List[Dict[str, Any]]:
        """Get reminder history for an application"""
        pass
    
    @abstractmethod
    async def cancel_reminders(self, application_id: str) -> None:
        """Cancel all pending reminders for an application"""
        pass
