from pydantic import BaseModel, Field, field_validator
from datetime import datetime, timedelta
from typing import Optional, Any, Dict, List
from beanie import PydanticObjectId
import pytz
from app.models.job_application import ApplicationStatus, ReminderPreferences


class JobApplicationBase(BaseModel):
    company: str = Field(..., min_length=1, max_length=255)
    role: str = Field(..., min_length=1, max_length=255)
    job_description: str = Field(..., min_length=1)
    resume_content: str = Field(..., min_length=1)
    deadline: Optional[datetime] = None
    
    # Contact information for reminders
    user_email: str = Field(..., description="Email address for sending reminders")
    user_phone: Optional[str] = Field(default=None, max_length=20)
    
    # Timezone information
    user_timezone: Optional[str] = Field(default="UTC", description="User's timezone (e.g., 'America/New_York')")

    @field_validator('deadline', mode='before')
    @classmethod 
    def set_default_deadline(cls, v):
        if v is None:
            return datetime.utcnow() + timedelta(weeks=4)
        return v
    
    @field_validator('user_timezone')
    @classmethod
    def validate_timezone(cls, v):
        """Validate that the timezone is a valid timezone string"""
        if v is None:
            return "UTC"
        try:
            pytz.timezone(v)
            return v
        except pytz.exceptions.UnknownTimeZoneError:
            # If invalid timezone provided, default to UTC
            return "UTC"
    
    @field_validator('user_email')
    @classmethod
    def validate_email(cls, v):
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, v):
            raise ValueError('Invalid email format')
        return v.lower()


class JobApplicationCreate(JobApplicationBase):
    reminder_preferences: Optional[Dict] = Field(default_factory=ReminderPreferences)


class JobApplicationUpdate(BaseModel):
    company: Optional[str] = Field(None, min_length=1, max_length=255)
    role: Optional[str] = Field(None, min_length=1, max_length=255)
    job_description: Optional[str] = Field(None, min_length=1)
    resume_content: Optional[str] = Field(None, min_length=1)
    deadline: Optional[datetime] = None
    user_email: Optional[str] = Field(None)
    user_phone: Optional[str] = Field(None, max_length=20)
    reminder_preferences: Optional[Dict] = None
    
    @field_validator('user_email')
    @classmethod
    def validate_email(cls, v):
        if v is not None:
            import re
            email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_pattern, v):
                raise ValueError('Invalid email format')
            return v.lower()
        return v


class JobApplicationStatusUpdate(BaseModel):
    status: ApplicationStatus


class JobApplication(JobApplicationBase):
    id: PydanticObjectId = Field(alias="_id", default=None)
    status: str
    workflow_id: str
    cover_letter: Optional[str] = None
    
    # Reminder system fields
    reminder_preferences: Dict = Field(default_factory=ReminderPreferences)
    reminder_history: List[Dict] = Field(default_factory=list)
    last_reminder_sent: Optional[datetime] = None
    reminder_count: int = Field(default=0)
    
    # Grace period and archiving
    grace_period_start: Optional[datetime] = None
    grace_period_days: int = Field(default=7)
    auto_archive_after_days: int = Field(default=90)
    archive_scheduled_date: Optional[datetime] = None
    
    # Timestamp fields
    created_at: datetime
    updated_at: datetime
    archived: bool
    archived_at: Optional[datetime] = None

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {
            PydanticObjectId: str,
            datetime: lambda v: v.isoformat(),
        }


class JobApplicationList(BaseModel):
    applications: list[JobApplication]
    total: int
    page: int
    per_page: int


class CoverLetterResponse(BaseModel):
    cover_letter: str
    generated_at: datetime


class ReminderPreferencesUpdate(BaseModel):
    email_enabled: Optional[bool] = None
    reminder_intervals: Optional[List[int]] = None
    grace_period_days: Optional[int] = Field(None, ge=1, le=30)
    auto_archive_after_days: Optional[int] = Field(None, ge=30, le=365)
    follow_up_enabled: Optional[bool] = None
    follow_up_intervals: Optional[List[int]] = None


class ReminderHistoryEntry(BaseModel):
    reminder_type: str
    sent_at: datetime
    status: str
    message_id: Optional[str] = None
    error_message: Optional[str] = None


class ReminderHistoryResponse(BaseModel):
    application_id: str
    reminders: List[ReminderHistoryEntry]
    total_reminders: int


class BulkArchiveRequest(BaseModel):
    application_ids: List[str] = Field(..., min_items=1)
    reason: Optional[str] = "Bulk archive operation"


class BulkArchiveResponse(BaseModel):
    archived_count: int
    failed_count: int
    failed_applications: List[Dict[str, str]] = Field(default_factory=list)


class SendReminderRequest(BaseModel):
    reminder_type: Optional[str] = None  # If not provided, will determine automatically
    force_send: bool = Field(default=False, description="Send reminder even if already sent")


class SendReminderResponse(BaseModel):
    success: bool
    message: str
    reminder_type: str
    message_id: Optional[str] = None


class ApplicationStats(BaseModel):
    total_applications: int
    active_applications: int
    archived_applications: int
    applications_with_upcoming_deadlines: int
    applications_overdue: int
    applications_in_grace_period: int
    total_reminders_sent: int


class EmailDeliveryStatus(BaseModel):
    message_id: str
    status: str
    timestamp: Optional[datetime] = None
    recipient: Optional[str] = None
    event: Optional[str] = None