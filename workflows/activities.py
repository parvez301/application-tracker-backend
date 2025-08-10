"""
Temporal Activities for Job Application Workflow
Handles all external system interactions and business logic operations
"""
import asyncio
import logging
from typing import Dict, Any, Optional
from datetime import datetime
from temporalio import activity

# Import our services - these will be initialized in the worker
from app.models.job_application import JobApplication
from app.services.gemini_service import GeminiService
from app.services.mailgun_service import MailgunEmailService
from app.services.reminder_service import ReminderService
from app.core.interfaces import ReminderType
from app.core.exceptions import ApplicationNotFoundError, CoverLetterGenerationError

logger = logging.getLogger(__name__)

# Global service instances - initialized by worker
gemini_service: Optional[GeminiService] = None
email_service: Optional[MailgunEmailService] = None
reminder_service: Optional[ReminderService] = None


def initialize_services():
    """Initialize services for activities"""
    global gemini_service, email_service, reminder_service
    
    try:
        gemini_service = GeminiService()
        email_service = MailgunEmailService()
        reminder_service = ReminderService(email_service)
        logger.info("Temporal activities services initialized")
    except Exception as e:
        logger.error(f"Failed to initialize services: {str(e)}")
        raise


@activity.defn
async def log_workflow_event(application_id: str, event: str, details: str = "") -> None:
    """Log workflow events for debugging and monitoring"""
    try:
        logger.info(f"Workflow Event - App {application_id}: {event} - {details}")
        
        # Could also save to database for audit trail
        application = await JobApplication.get(application_id)
        if application:
            await application.add_reminder_history(
                f"workflow_{event.lower().replace(' ', '_')}",
                "completed",
                error_message=details
            )
    except Exception as e:
        logger.error(f"Failed to log workflow event: {str(e)}")


@activity.defn
async def generate_cover_letter(application_id: str) -> str:
    """Generate cover letter for application"""
    try:
        if not gemini_service:
            raise CoverLetterGenerationError("Gemini service not initialized")
        
        application = await JobApplication.get(application_id)
        if not application:
            raise ApplicationNotFoundError(f"Application {application_id} not found")
        
        logger.info(f"Generating cover letter for {application.company} - {application.role}")
        
        cover_letter = await gemini_service.generate_cover_letter(
            company=application.company,
            role=application.role,
            job_description=application.job_description,
            resume_content=application.resume_content
        )
        
        # Update application with cover letter
        application.cover_letter = cover_letter
        application.updated_at = datetime.utcnow()
        await application.save()
        
        logger.info(f"Cover letter generated and saved for application {application_id}")
        return cover_letter
        
    except Exception as e:
        logger.error(f"Failed to generate cover letter for {application_id}: {str(e)}")
        raise


@activity.defn
async def update_application_status(application_id: str, new_status: str) -> None:
    """Update application status in database"""
    try:
        application = await JobApplication.get(application_id)
        if not application:
            raise ApplicationNotFoundError(f"Application {application_id} not found")
        
        old_status = application.status
        await application.update_status(new_status)
        
        logger.info(f"Application {application_id} status updated: {old_status} -> {new_status}")
        
    except Exception as e:
        logger.error(f"Failed to update application status: {str(e)}")
        raise


@activity.defn
async def send_deadline_reminder(application_id: str) -> bool:
    """Send deadline reminder email"""
    try:
        if not reminder_service:
            logger.error("Reminder service not initialized")
            return False
        
        application = await JobApplication.get(application_id)
        if not application:
            raise ApplicationNotFoundError(f"Application {application_id} not found")
        
        # Determine appropriate reminder type based on deadline
        days_until_deadline = application.get_days_until_deadline()
        
        if days_until_deadline <= 1:
            reminder_type = ReminderType.DEADLINE_1_DAY
        elif days_until_deadline <= 7:
            reminder_type = ReminderType.DEADLINE_7_DAYS
        elif days_until_deadline <= 14:
            reminder_type = ReminderType.DEADLINE_14_DAYS
        else:
            reminder_type = ReminderType.DEADLINE_30_DAYS
        
        success = await reminder_service.send_reminder(application_id, reminder_type)
        
        logger.info(f"Deadline reminder for {application_id}: {'sent' if success else 'failed'}")
        return success
        
    except Exception as e:
        logger.error(f"Failed to send deadline reminder for {application_id}: {str(e)}")
        return False


@activity.defn
async def send_grace_period_notification(application_id: str) -> bool:
    """Send grace period start notification"""
    try:
        if not reminder_service:
            logger.error("Reminder service not initialized")
            return False
        
        success = await reminder_service.send_reminder(
            application_id, 
            ReminderType.GRACE_PERIOD_START
        )
        
        logger.info(f"Grace period notification for {application_id}: {'sent' if success else 'failed'}")
        return success
        
    except Exception as e:
        logger.error(f"Failed to send grace period notification for {application_id}: {str(e)}")
        return False


@activity.defn
async def send_follow_up_reminder(application_id: str) -> bool:
    """Send follow-up reminder email"""
    try:
        if not reminder_service:
            logger.error("Reminder service not initialized")
            return False
        
        success = await reminder_service.send_reminder(
            application_id, 
            ReminderType.FOLLOW_UP
        )
        
        logger.info(f"Follow-up reminder for {application_id}: {'sent' if success else 'failed'}")
        return success
        
    except Exception as e:
        logger.error(f"Failed to send follow-up reminder for {application_id}: {str(e)}")
        return False


@activity.defn
async def send_archive_warning(application_id: str) -> bool:
    """Send auto-archive warning email"""
    try:
        if not reminder_service:
            logger.error("Reminder service not initialized")
            return False
        
        success = await reminder_service.send_reminder(
            application_id, 
            ReminderType.AUTO_ARCHIVE_WARNING
        )
        
        logger.info(f"Archive warning for {application_id}: {'sent' if success else 'failed'}")
        return success
        
    except Exception as e:
        logger.error(f"Failed to send archive warning for {application_id}: {str(e)}")
        return False


@activity.defn
async def archive_application(application_id: str, reason: str = "Auto-archived") -> bool:
    """Archive application"""
    try:
        application = await JobApplication.get(application_id)
        if not application:
            raise ApplicationNotFoundError(f"Application {application_id} not found")
        
        await application.archive(reason)
        
        logger.info(f"Application {application_id} archived: {reason}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to archive application {application_id}: {str(e)}")
        return False


@activity.defn
async def start_grace_period(application_id: str) -> bool:
    """Start grace period for application"""
    try:
        application = await JobApplication.get(application_id)
        if not application:
            raise ApplicationNotFoundError(f"Application {application_id} not found")
        
        await application.start_grace_period()
        
        logger.info(f"Grace period started for application {application_id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to start grace period for {application_id}: {str(e)}")
        return False


@activity.defn
async def check_application_needs_archiving(application_id: str) -> bool:
    """Check if application needs to be archived"""
    try:
        application = await JobApplication.get(application_id)
        if not application:
            return False
        
        needs_archiving = application.needs_archiving()
        logger.info(f"Application {application_id} needs archiving: {needs_archiving}")
        
        return needs_archiving
        
    except Exception as e:
        logger.error(f"Failed to check archiving status for {application_id}: {str(e)}")
        return False


@activity.defn
async def get_next_reminder_for_application(application_id: str) -> Optional[str]:
    """Get the next reminder type that should be sent for an application"""
    try:
        application = await JobApplication.get(application_id)
        if not application:
            return None
        
        next_reminder = application.get_next_reminder_type()
        logger.info(f"Next reminder for application {application_id}: {next_reminder}")
        
        return next_reminder
        
    except Exception as e:
        logger.error(f"Failed to get next reminder for {application_id}: {str(e)}")
        return None


@activity.defn
async def bulk_process_reminders() -> Dict[str, Any]:
    """Process reminders for all applications that need them"""
    try:
        if not reminder_service:
            logger.error("Reminder service not initialized")
            return {"error": "Service not available"}
        
        results = await reminder_service.send_bulk_reminders()
        
        logger.info(f"Bulk reminder processing completed: {results}")
        return results
        
    except Exception as e:
        logger.error(f"Bulk reminder processing failed: {str(e)}")
        return {"error": str(e)}


@activity.defn
async def bulk_process_archiving() -> Dict[str, Any]:
    """Process auto-archiving for all applications that need it"""
    try:
        if not reminder_service:
            logger.error("Reminder service not initialized")
            return {"error": "Service not available"}
        
        results = await reminder_service.process_auto_archiving()
        
        logger.info(f"Bulk archiving processing completed: {results}")
        return results
        
    except Exception as e:
        logger.error(f"Bulk archiving processing failed: {str(e)}")
        return {"error": str(e)}