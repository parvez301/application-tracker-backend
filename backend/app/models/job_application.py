from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional

from beanie import Document, Indexed
from pydantic import Field, field_validator
from pymongo import ASCENDING, TEXT, IndexModel


class ApplicationStatus(str, Enum):
    APPLIED = "Applied"
    INTERVIEW = "Interview"
    OFFER = "Offer"
    REJECTED = "Rejected"
    WITHDRAWN = "Withdrawn"
    ARCHIVED = "Archived"


class ReminderPreferences(dict):
    """Reminder preferences configuration"""

    def __init__(self, **kwargs):
        defaults = {
            "email_enabled": True,
            "reminder_intervals": [30, 14, 7],  # days before deadline
            "grace_period_days": 7,
            "auto_archive_after_days": 90,
            "follow_up_enabled": True,
            "follow_up_intervals": [
                7,
                14,
            ],  # days after deadline for follow-up suggestions
        }
        defaults.update(kwargs)
        super().__init__(defaults)


class ReminderHistory(dict):
    """Individual reminder history entry"""

    def __init__(self, **kwargs):
        defaults = {
            "reminder_type": "",
            "sent_at": None,
            "status": "pending",  # pending, sent, failed, delivered
            "message_id": None,
            "error_message": None,
        }
        defaults.update(kwargs)
        super().__init__(defaults)


class JobApplication(Document):
    # Basic application fields
    company: Indexed(str) = Field(..., max_length=255)
    role: Indexed(str) = Field(..., max_length=255)
    job_description: str = Field(...)
    resume_content: str = Field(...)
    deadline: Indexed(datetime) = Field(
        default_factory=lambda: datetime.utcnow() + timedelta(weeks=4)
    )
    status: Indexed(str) = Field(default=ApplicationStatus.APPLIED.value)
    workflow_id: Indexed(str, unique=True) = Field(...)
    cover_letter: Optional[str] = Field(default=None)

    # Contact information for reminders
    user_email: str = Field(..., description="Email address for sending reminders")
    user_phone: Optional[str] = Field(default=None, max_length=20)
    user_timezone: str = Field(default="UTC", description="User's timezone")

    # Reminder system fields
    reminder_preferences: Dict = Field(default_factory=ReminderPreferences)
    reminder_history: List[Dict] = Field(default_factory=list)
    last_reminder_sent: Optional[datetime] = Field(default=None)
    reminder_count: int = Field(default=0)

    # Grace period and archiving
    grace_period_start: Optional[datetime] = Field(default=None)
    grace_period_days: int = Field(default=7)
    auto_archive_after_days: int = Field(default=90)
    archive_scheduled_date: Optional[datetime] = Field(default=None)

    # Timestamp fields
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    archived: bool = Field(default=False)
    archived_at: Optional[datetime] = Field(default=None)

    @field_validator("user_email")
    @classmethod
    def validate_email(cls, v):
        import re

        email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(email_pattern, v):
            raise ValueError("Invalid email format")
        return v.lower()

    @field_validator("reminder_preferences", mode="before")
    @classmethod
    def validate_reminder_preferences(cls, v):
        if isinstance(v, dict):
            return ReminderPreferences(**v)
        return v

    class Settings:
        name = "job_applications"
        indexes = [
            IndexModel([("company", TEXT), ("role", TEXT)], name="text_search_idx"),
            IndexModel([("created_at", ASCENDING)], name="created_at_idx"),
            IndexModel([("deadline", ASCENDING)], name="deadline_idx"),
            IndexModel([("status", ASCENDING)], name="status_idx"),
            IndexModel([("archived", ASCENDING)], name="archived_idx"),
            IndexModel(
                [("workflow_id", ASCENDING)], name="workflow_id_idx", unique=True
            ),
            IndexModel([("user_email", ASCENDING)], name="user_email_idx"),
            IndexModel([("last_reminder_sent", ASCENDING)], name="reminder_idx"),
            IndexModel([("grace_period_start", ASCENDING)], name="grace_period_idx"),
            IndexModel(
                [("archive_scheduled_date", ASCENDING)], name="archive_schedule_idx"
            ),
        ]

    def __str__(self) -> str:
        return f"JobApplication(id={self.id}, company='{self.company}', role='{self.role}', status='{self.status}')"

    def __repr__(self) -> str:
        return self.__str__()

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat(),
        }

    async def update_status(self, new_status: str) -> "JobApplication":
        """Update the application status and updated_at timestamp."""
        self.status = new_status
        self.updated_at = datetime.utcnow()
        await self.save()
        return self

    async def archive(self, reason: str = "Manual archive") -> "JobApplication":
        """Archive the application."""
        self.archived = True
        self.status = ApplicationStatus.ARCHIVED.value
        self.archived_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

        # Add archive event to history
        self.reminder_history.append(
            ReminderHistory(
                **{
                    "reminder_type": "archived",
                    "sent_at": datetime.utcnow(),
                    "status": "completed",
                    "message": reason,
                }
            )
        )

        await self.save()
        return self

    async def add_reminder_history(
        self,
        reminder_type: str,
        status: str,
        message_id: str = None,
        error_message: str = None,
    ) -> "JobApplication":
        """Add an entry to reminder history"""
        history_entry = ReminderHistory(
            **{
                "reminder_type": reminder_type,
                "sent_at": datetime.utcnow(),
                "status": status,
                "message_id": message_id,
                "error_message": error_message,
            }
        )

        self.reminder_history.append(history_entry)
        self.last_reminder_sent = datetime.utcnow()
        self.reminder_count += 1
        self.updated_at = datetime.utcnow()

        await self.save()
        return self

    async def start_grace_period(self) -> "JobApplication":
        """Start grace period for the application"""
        if not self.grace_period_start:
            self.grace_period_start = datetime.utcnow()
            self.archive_scheduled_date = self.grace_period_start + timedelta(
                days=self.grace_period_days
            )
            self.updated_at = datetime.utcnow()
            await self.save()

        return self

    def get_days_until_deadline(self) -> int:
        """Get number of days until deadline"""
        if self.deadline:
            delta = self.deadline - datetime.utcnow()
            return max(0, delta.days)
        return 0

    def get_days_since_application(self) -> int:
        """Get number of days since application was created"""
        delta = datetime.utcnow() - self.created_at
        return delta.days

    def is_overdue(self) -> bool:
        """Check if application is past deadline"""
        return self.deadline and datetime.utcnow() > self.deadline

    def needs_archiving(self) -> bool:
        """Check if application needs to be archived"""
        if self.archived:
            return False

        # Check if in grace period and grace period has ended
        if self.grace_period_start:
            grace_end = self.grace_period_start + timedelta(days=self.grace_period_days)
            if datetime.utcnow() > grace_end and self.status in [
                ApplicationStatus.APPLIED.value,
                ApplicationStatus.INTERVIEW.value,
            ]:
                return True

        # Check if past auto-archive date
        if (
            self.archive_scheduled_date
            and datetime.utcnow() > self.archive_scheduled_date
        ):
            return True

        return False

    def get_next_reminder_type(self) -> Optional[str]:
        """Get the next reminder type that should be sent"""
        if self.archived or self.status in [
            ApplicationStatus.OFFER.value,
            ApplicationStatus.REJECTED.value,
            ApplicationStatus.WITHDRAWN.value,
        ]:
            return None

        days_until_deadline = self.get_days_until_deadline()
        intervals = self.reminder_preferences.get("reminder_intervals", [30, 14, 7])

        # Check which reminders have been sent
        sent_types = [
            entry["reminder_type"]
            for entry in self.reminder_history
            if entry["status"] in ["sent", "delivered"]
        ]

        # Check deadline reminders
        for interval in sorted(intervals, reverse=True):
            reminder_type = f"deadline_{interval}_days"
            if days_until_deadline <= interval and reminder_type not in sent_types:
                return reminder_type

        # Check if deadline passed and grace period should start
        if (
            self.is_overdue()
            and not self.grace_period_start
            and "grace_period_start" not in sent_types
        ):
            return "grace_period_start"

        # Check follow-up reminders after deadline
        if self.is_overdue():
            days_past_deadline = (datetime.utcnow() - self.deadline).days
            follow_up_intervals = self.reminder_preferences.get(
                "follow_up_intervals", [7, 14]
            )

            for interval in sorted(follow_up_intervals):
                reminder_type = f"follow_up_{interval}_days"
                if days_past_deadline >= interval and reminder_type not in sent_types:
                    return reminder_type

        return None

    @classmethod
    async def get_by_workflow_id(cls, workflow_id: str) -> Optional["JobApplication"]:
        """Get application by workflow ID."""
        return await cls.find_one(cls.workflow_id == workflow_id)

    @classmethod
    async def get_active_applications(cls) -> list["JobApplication"]:
        """Get all non-archived applications."""
        return await cls.find(cls.archived == False).to_list()

    @classmethod
    async def get_applications_by_status(cls, status: str) -> list["JobApplication"]:
        """Get applications by status."""
        return await cls.find(cls.status == status).to_list()

    @classmethod
    async def search_applications(cls, query: str) -> list["JobApplication"]:
        """Search applications by company or role."""
        return await cls.find(
            {
                "$or": [
                    {"company": {"$regex": query, "$options": "i"}},
                    {"role": {"$regex": query, "$options": "i"}},
                ]
            }
        ).to_list()

    @classmethod
    async def get_applications_with_upcoming_deadlines(
        cls, days: int = 7
    ) -> list["JobApplication"]:
        """Get applications with deadlines in the next N days."""
        from datetime import datetime, timedelta

        now = datetime.utcnow()
        future = now + timedelta(days=days)

        return await cls.find(
            {
                "deadline": {"$gte": now, "$lte": future},
                "archived": False,
                "status": {
                    "$in": [
                        ApplicationStatus.APPLIED.value,
                        ApplicationStatus.INTERVIEW.value,
                    ]
                },
            }
        ).to_list()

    @classmethod
    async def get_overdue_applications(cls) -> list["JobApplication"]:
        """Get applications that are overdue for archiving."""
        from datetime import datetime, timedelta

        # Applications overdue by 1 week past deadline
        overdue_threshold = datetime.utcnow() - timedelta(weeks=1)

        return await cls.find(
            {
                "deadline": {"$lt": overdue_threshold},
                "archived": False,
                "status": {
                    "$in": [
                        ApplicationStatus.APPLIED.value,
                        ApplicationStatus.INTERVIEW.value,
                    ]
                },
            }
        ).to_list()

    @classmethod
    async def get_applications_needing_reminders(cls) -> list["JobApplication"]:
        """Get applications that need reminders sent"""
        now = datetime.utcnow()

        return await cls.find(
            {
                "archived": False,
                "status": {
                    "$in": [
                        ApplicationStatus.APPLIED.value,
                        ApplicationStatus.INTERVIEW.value,
                    ]
                },
                "$or": [
                    # Applications with upcoming deadlines
                    {"deadline": {"$gte": now, "$lte": now + timedelta(days=30)}},
                    # Applications past deadline but not in grace period
                    {"deadline": {"$lt": now}, "grace_period_start": None},
                    # Applications in grace period
                    {"grace_period_start": {"$ne": None}, "archived": False},
                ],
            }
        ).to_list()

    @classmethod
    async def get_applications_for_archiving(cls) -> list["JobApplication"]:
        """Get applications that should be archived"""
        now = datetime.utcnow()

        return await cls.find(
            {
                "archived": False,
                "$or": [
                    # Applications with scheduled archive date in the past
                    {"archive_scheduled_date": {"$lt": now}},
                    # Applications overdue by more than grace period
                    {
                        "deadline": {"$lt": now - timedelta(days=7)},
                        "status": {
                            "$in": [
                                ApplicationStatus.APPLIED.value,
                                ApplicationStatus.INTERVIEW.value,
                            ]
                        },
                        "grace_period_start": None,
                    },
                ],
            }
        ).to_list()

    @classmethod
    async def get_applications_by_user_email(
        cls, user_email: str
    ) -> list["JobApplication"]:
        """Get all applications for a specific user"""
        return await cls.find({"user_email": user_email}).to_list()

    @classmethod
    async def get_applications_with_reminders_due(cls) -> list["JobApplication"]:
        """Get applications that have reminders due to be sent"""
        applications = await cls.get_applications_needing_reminders()

        # Filter to only those that actually need a reminder sent
        apps_needing_reminders = []
        for app in applications:
            next_reminder = app.get_next_reminder_type()
            if next_reminder:
                apps_needing_reminders.append(app)

        return apps_needing_reminders
