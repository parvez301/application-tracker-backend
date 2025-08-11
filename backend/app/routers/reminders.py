"""
Reminders Router - API endpoints for reminder management
Follows REST principles and clean architecture patterns
"""

import logging
from datetime import datetime
from typing import List, Optional

from app.core.dependency_injection import (get_application_service,
                                           get_reminder_service)
from app.core.exceptions import ApplicationNotFoundError
from app.core.interfaces import ReminderType
from app.models.job_application import JobApplication
from app.schemas import (ApplicationStats, BulkArchiveRequest,
                         BulkArchiveResponse, EmailDeliveryStatus)
from app.schemas import JobApplication as JobApplicationSchema
from app.schemas import (ReminderHistoryEntry, ReminderHistoryResponse,
                         ReminderPreferencesUpdate, SendReminderRequest,
                         SendReminderResponse)
from app.services.application_service import ApplicationService
from app.services.reminder_service import ReminderService
from fastapi import APIRouter, Depends, HTTPException, Query, status

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/reminders", tags=["reminders"])


@router.get("/stats", response_model=ApplicationStats)
async def get_application_stats(
    service: ApplicationService = Depends(get_application_service),
) -> ApplicationStats:
    """Get comprehensive application statistics"""
    try:
        # Get various application counts
        all_apps = await JobApplication.find().to_list()
        active_apps = await JobApplication.get_active_applications()

        upcoming_deadlines = (
            await JobApplication.get_applications_with_upcoming_deadlines(7)
        )
        overdue_apps = await JobApplication.get_overdue_applications()

        # Count applications in grace period
        grace_period_count = sum(
            1 for app in all_apps if app.grace_period_start and not app.archived
        )

        # Count total reminders sent
        total_reminders = sum(len(app.reminder_history) for app in all_apps)

        return ApplicationStats(
            total_applications=len(all_apps),
            active_applications=len(active_apps),
            archived_applications=len([app for app in all_apps if app.archived]),
            applications_with_upcoming_deadlines=len(upcoming_deadlines),
            applications_overdue=len(overdue_apps),
            applications_in_grace_period=grace_period_count,
            total_reminders_sent=total_reminders,
        )

    except Exception as e:
        logger.error(f"Error getting application stats: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve application statistics",
        )


@router.get("/{application_id}/history", response_model=ReminderHistoryResponse)
async def get_reminder_history(
    application_id: str,
    reminder_service: ReminderService = Depends(get_reminder_service),
) -> ReminderHistoryResponse:
    """Get reminder history for a specific application"""
    try:
        history = await reminder_service.get_reminder_history(application_id)

        reminders = [ReminderHistoryEntry(**entry) for entry in history]

        return ReminderHistoryResponse(
            application_id=application_id,
            reminders=reminders,
            total_reminders=len(reminders),
        )

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    except Exception as e:
        logger.error(f"Error getting reminder history for {application_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve reminder history",
        )


@router.post("/{application_id}/send", response_model=SendReminderResponse)
async def send_reminder(
    application_id: str,
    request: SendReminderRequest,
    reminder_service: ReminderService = Depends(get_reminder_service),
) -> SendReminderResponse:
    """Send a specific reminder for an application"""
    try:
        # Get application to determine reminder type if not specified
        application = await JobApplication.get(application_id)
        if not application:
            raise ApplicationNotFoundError(f"Application {application_id} not found")

        # Determine reminder type
        if request.reminder_type:
            reminder_type_str = request.reminder_type
        else:
            reminder_type_str = application.get_next_reminder_type()
            if not reminder_type_str:
                return SendReminderResponse(
                    success=False,
                    message="No reminders needed for this application",
                    reminder_type="none",
                )

        # Parse reminder type
        reminder_type = _parse_reminder_type(reminder_type_str)

        # Check if reminder already sent (unless force_send is True)
        if not request.force_send:
            sent_types = [
                entry["reminder_type"]
                for entry in application.reminder_history
                if entry["status"] in ["sent", "delivered"]
            ]
            if reminder_type_str in sent_types:
                return SendReminderResponse(
                    success=False,
                    message=f"Reminder {reminder_type_str} already sent",
                    reminder_type=reminder_type_str,
                )

        # Send reminder
        success = await reminder_service.send_reminder(application_id, reminder_type)

        return SendReminderResponse(
            success=success,
            message=f"Reminder {reminder_type_str} {'sent successfully' if success else 'failed to send'}",
            reminder_type=reminder_type_str,
            message_id=None,  # Could be enhanced to return actual message ID
        )

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    except Exception as e:
        logger.error(f"Error sending reminder for {application_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send reminder",
        )


@router.post("/bulk-send")
async def send_bulk_reminders(
    reminder_service: ReminderService = Depends(get_reminder_service),
):
    """Send reminders for all applications that need them"""
    try:
        results = await reminder_service.send_bulk_reminders()
        return results

    except Exception as e:
        logger.error(f"Error in bulk reminder sending: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process bulk reminders",
        )


@router.post("/bulk-archive", response_model=BulkArchiveResponse)
async def bulk_archive_applications(
    request: BulkArchiveRequest,
    service: ApplicationService = Depends(get_application_service),
) -> BulkArchiveResponse:
    """Archive multiple applications"""
    try:
        archived_count = 0
        failed_count = 0
        failed_applications = []

        for app_id in request.application_ids:
            try:
                application = await JobApplication.get(app_id)
                if application:
                    await application.archive(request.reason)
                    archived_count += 1
                else:
                    failed_count += 1
                    failed_applications.append(
                        {"application_id": app_id, "error": "Application not found"}
                    )
            except Exception as e:
                failed_count += 1
                failed_applications.append({"application_id": app_id, "error": str(e)})

        return BulkArchiveResponse(
            archived_count=archived_count,
            failed_count=failed_count,
            failed_applications=failed_applications,
        )

    except Exception as e:
        logger.error(f"Error in bulk archiving: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process bulk archive operation",
        )


@router.post("/process-archiving")
async def process_auto_archiving(
    reminder_service: ReminderService = Depends(get_reminder_service),
):
    """Process applications that need auto-archiving"""
    try:
        results = await reminder_service.process_auto_archiving()
        return results

    except Exception as e:
        logger.error(f"Error in auto-archiving process: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process auto-archiving",
        )


@router.get("/due")
async def get_applications_with_due_reminders():
    """Get applications that have reminders due to be sent"""
    try:
        applications = await JobApplication.get_applications_with_reminders_due()

        due_reminders = []
        for app in applications:
            next_reminder = app.get_next_reminder_type()
            if next_reminder:
                due_reminders.append(
                    {
                        "application_id": str(app.id),
                        "company": app.company,
                        "role": app.role,
                        "next_reminder_type": next_reminder,
                        "days_until_deadline": app.get_days_until_deadline(),
                        "days_since_application": app.get_days_since_application(),
                        "last_reminder_sent": (
                            app.last_reminder_sent.isoformat()
                            if app.last_reminder_sent
                            else None
                        ),
                    }
                )

        return {
            "total_applications": len(due_reminders),
            "due_reminders": due_reminders,
        }

    except Exception as e:
        logger.error(f"Error getting applications with due reminders: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve applications with due reminders",
        )


@router.get("/overdue")
async def get_overdue_applications():
    """Get applications that are overdue for action"""
    try:
        overdue_apps = await JobApplication.get_overdue_applications()
        archiving_apps = await JobApplication.get_applications_for_archiving()

        overdue_data = []
        for app in overdue_apps:
            overdue_data.append(
                {
                    "application_id": str(app.id),
                    "company": app.company,
                    "role": app.role,
                    "deadline": app.deadline.isoformat() if app.deadline else None,
                    "days_overdue": (
                        app.deadline and (app.deadline - app.created_at).days
                    )
                    or 0,
                    "status": app.status,
                    "grace_period_active": bool(app.grace_period_start),
                    "needs_archiving": app.needs_archiving(),
                }
            )

        return {
            "overdue_applications": len(overdue_apps),
            "applications_for_archiving": len(archiving_apps),
            "applications": overdue_data,
        }

    except Exception as e:
        logger.error(f"Error getting overdue applications: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve overdue applications",
        )


@router.put("/{application_id}/preferences", response_model=JobApplicationSchema)
async def update_reminder_preferences(
    application_id: str,
    preferences: ReminderPreferencesUpdate,
    service: ApplicationService = Depends(get_application_service),
) -> JobApplicationSchema:
    """Update reminder preferences for an application"""
    try:
        application = await JobApplication.get(application_id)
        if not application:
            raise ApplicationNotFoundError(f"Application {application_id} not found")

        # Update preferences
        current_prefs = application.reminder_preferences
        update_data = preferences.model_dump(exclude_unset=True)

        for key, value in update_data.items():
            if value is not None:
                current_prefs[key] = value

        application.reminder_preferences = current_prefs
        application.updated_at = datetime.utcnow()
        await application.save()

        return JobApplicationSchema(**application.model_dump())

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    except Exception as e:
        logger.error(
            f"Error updating reminder preferences for {application_id}: {str(e)}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update reminder preferences",
        )


@router.delete("/{application_id}/cancel")
async def cancel_reminders(
    application_id: str,
    reminder_service: ReminderService = Depends(get_reminder_service),
):
    """Cancel all pending reminders for an application"""
    try:
        await reminder_service.cancel_reminders(application_id)

        return {
            "message": f"All reminders cancelled for application {application_id}",
            "application_id": application_id,
        }

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    except Exception as e:
        logger.error(f"Error cancelling reminders for {application_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to cancel reminders",
        )


def _parse_reminder_type(reminder_string: str) -> ReminderType:
    """Parse reminder string to ReminderType enum"""
    mapping = {
        "deadline_30_days": ReminderType.DEADLINE_30_DAYS,
        "deadline_14_days": ReminderType.DEADLINE_14_DAYS,
        "deadline_7_days": ReminderType.DEADLINE_7_DAYS,
        "deadline_1_days": ReminderType.DEADLINE_1_DAY,
        "grace_period_start": ReminderType.GRACE_PERIOD_START,
        "auto_archive_warning": ReminderType.AUTO_ARCHIVE_WARNING,
        "follow_up_7_days": ReminderType.FOLLOW_UP,
        "follow_up_14_days": ReminderType.FOLLOW_UP,
    }

    return mapping.get(reminder_string, ReminderType.DEADLINE_7_DAYS)
