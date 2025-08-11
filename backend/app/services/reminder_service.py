"""
Reminder Service - Implementation of IReminderService
Follows Single Responsibility Principle and Interface Segregation Principle
"""

import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from app.core.exceptions import ApplicationNotFoundError
from app.core.interfaces import (EmailTemplate, IEmailService,
                                 IReminderService, ReminderType)
from app.models.job_application import JobApplication

logger = logging.getLogger(__name__)


class ReminderService(IReminderService):
    """
    Reminder service implementation.
    Handles all reminder-related operations with email integration.
    """

    def __init__(self, email_service: IEmailService):
        self._email_service = email_service
        logger.info("ReminderService initialized")

    async def schedule_reminders(self, application: JobApplication) -> None:
        """Schedule all reminders for an application"""
        try:
            logger.info(
                f"Scheduling reminders for application {application.id} - {application.company}"
            )

            # This method is primarily used for initialization
            # The actual scheduling is handled by Temporal workflows
            # We just ensure the application has proper reminder settings

            if not application.reminder_preferences.get("email_enabled", True):
                logger.info(
                    f"Email reminders disabled for application {application.id}"
                )
                return

            # Log scheduled reminder types
            intervals = application.reminder_preferences.get(
                "reminder_intervals", [30, 14, 7]
            )
            logger.info(
                f"Reminder intervals configured: {intervals} days before deadline"
            )

            # Update the application to mark reminders as scheduled
            application.updated_at = datetime.utcnow()
            await application.save()

            logger.info(
                f"Reminders scheduled successfully for application {application.id}"
            )

        except Exception as e:
            logger.error(
                f"Failed to schedule reminders for application {application.id}: {str(e)}"
            )
            raise

    async def send_reminder(
        self, application_id: str, reminder_type: ReminderType
    ) -> bool:
        """Send a specific reminder"""
        try:
            logger.info(
                f"Sending {reminder_type.value} reminder for application {application_id}"
            )

            # Get application
            application = await JobApplication.get(application_id)
            if not application:
                raise ApplicationNotFoundError(
                    f"Application {application_id} not found"
                )

            # Check if reminders are enabled
            if not application.reminder_preferences.get("email_enabled", True):
                logger.info(f"Reminders disabled for application {application_id}")
                await application.add_reminder_history(
                    reminder_type.value, "skipped", error_message="Reminders disabled"
                )
                return False

            # Determine template and prepare data
            template_data = self._prepare_template_data(application, reminder_type)
            email_template = self._get_email_template(reminder_type)
            subject = self._get_email_subject(application, reminder_type)

            # Send email
            success = await self._email_service.send_reminder_email(
                to_email=application.user_email,
                subject=subject,
                template_name=email_template,
                template_data=template_data,
            )

            # Update reminder history
            status = "sent" if success else "failed"
            await application.add_reminder_history(
                reminder_type.value,
                status,
                message_id=None,  # Mailgun service could return message ID
                error_message=None if success else "Email sending failed",
            )

            # Handle special reminder types
            if success:
                if reminder_type == ReminderType.GRACE_PERIOD_START:
                    await application.start_grace_period()
                elif reminder_type == ReminderType.AUTO_ARCHIVE_WARNING:
                    # Schedule archive if not already scheduled
                    if not application.archive_scheduled_date:
                        archive_date = datetime.utcnow() + timedelta(
                            days=3
                        )  # 3 days warning
                        application.archive_scheduled_date = archive_date
                        await application.save()

            logger.info(
                f"Reminder {reminder_type.value} for application {application_id}: {'sent' if success else 'failed'}"
            )
            return success

        except ApplicationNotFoundError:
            raise
        except Exception as e:
            logger.error(
                f"Failed to send reminder {reminder_type.value} for application {application_id}: {str(e)}"
            )
            return False

    async def get_reminder_history(self, application_id: str) -> List[Dict[str, Any]]:
        """Get reminder history for an application"""
        try:
            application = await JobApplication.get(application_id)
            if not application:
                raise ApplicationNotFoundError(
                    f"Application {application_id} not found"
                )

            return application.reminder_history

        except Exception as e:
            logger.error(
                f"Failed to get reminder history for application {application_id}: {str(e)}"
            )
            raise

    async def cancel_reminders(self, application_id: str) -> None:
        """Cancel all pending reminders for an application"""
        try:
            logger.info(f"Cancelling reminders for application {application_id}")

            application = await JobApplication.get(application_id)
            if not application:
                raise ApplicationNotFoundError(
                    f"Application {application_id} not found"
                )

            # Add cancellation entry to history
            await application.add_reminder_history(
                "reminders_cancelled",
                "completed",
                error_message="All reminders cancelled",
            )

            logger.info(f"Reminders cancelled for application {application_id}")

        except Exception as e:
            logger.error(
                f"Failed to cancel reminders for application {application_id}: {str(e)}"
            )
            raise

    async def send_bulk_reminders(self) -> Dict[str, Any]:
        """Send reminders for all applications that need them"""
        try:
            logger.info("Starting bulk reminder processing")

            # Get applications needing reminders
            applications = await JobApplication.get_applications_with_reminders_due()

            results = {
                "total_applications": len(applications),
                "reminders_sent": 0,
                "reminders_failed": 0,
                "processed_applications": [],
            }

            for application in applications:
                try:
                    next_reminder = application.get_next_reminder_type()
                    if not next_reminder:
                        continue

                    reminder_type = self._parse_reminder_type(next_reminder)
                    success = await self.send_reminder(
                        str(application.id), reminder_type
                    )

                    result_entry = {
                        "application_id": str(application.id),
                        "company": application.company,
                        "role": application.role,
                        "reminder_type": next_reminder,
                        "success": success,
                    }

                    results["processed_applications"].append(result_entry)

                    if success:
                        results["reminders_sent"] += 1
                    else:
                        results["reminders_failed"] += 1

                except Exception as e:
                    logger.error(
                        f"Failed to process reminder for application {application.id}: {str(e)}"
                    )
                    results["reminders_failed"] += 1

            logger.info(
                f"Bulk reminder processing completed: {results['reminders_sent']} sent, {results['reminders_failed']} failed"
            )
            return results

        except Exception as e:
            logger.error(f"Bulk reminder processing failed: {str(e)}")
            raise

    async def process_auto_archiving(self) -> Dict[str, Any]:
        """Process applications that need to be auto-archived"""
        try:
            logger.info("Starting auto-archiving process")

            applications = await JobApplication.get_applications_for_archiving()

            results = {
                "total_applications": len(applications),
                "archived_count": 0,
                "failed_count": 0,
                "archived_applications": [],
            }

            for application in applications:
                try:
                    # Send final warning before archiving
                    await self.send_reminder(
                        str(application.id), ReminderType.AUTO_ARCHIVE_WARNING
                    )

                    # Archive the application
                    await application.archive("Auto-archived due to inactivity")

                    result_entry = {
                        "application_id": str(application.id),
                        "company": application.company,
                        "role": application.role,
                        "archived_at": application.archived_at.isoformat(),
                    }

                    results["archived_applications"].append(result_entry)
                    results["archived_count"] += 1

                    logger.info(
                        f"Auto-archived application {application.id} - {application.company}"
                    )

                except Exception as e:
                    logger.error(
                        f"Failed to auto-archive application {application.id}: {str(e)}"
                    )
                    results["failed_count"] += 1

            logger.info(
                f"Auto-archiving completed: {results['archived_count']} archived, {results['failed_count']} failed"
            )
            return results

        except Exception as e:
            logger.error(f"Auto-archiving process failed: {str(e)}")
            raise

    def _prepare_template_data(
        self, application: JobApplication, reminder_type: ReminderType
    ) -> Dict[str, Any]:
        """Prepare template data for email"""
        data = {
            "company": application.company,
            "role": application.role,
            "deadline": (
                application.deadline.strftime("%B %d, %Y")
                if application.deadline
                else "Not set"
            ),
            "applied_date": application.created_at.strftime("%B %d, %Y"),
            "current_status": application.status,
            "days_remaining": application.get_days_until_deadline(),
            "days_since_application": application.get_days_since_application(),
        }

        # Add reminder-specific data
        if reminder_type in [
            ReminderType.DEADLINE_30_DAYS,
            ReminderType.DEADLINE_14_DAYS,
            ReminderType.DEADLINE_7_DAYS,
        ]:
            data["reminder_message"] = (
                f"Your application deadline is in {data['days_remaining']} days."
            )
            data["next_steps"] = (
                " Review your application status\n Follow up if needed\n Prepare for potential interviews"
            )

        elif reminder_type == ReminderType.GRACE_PERIOD_START:
            data["grace_period_end"] = (
                datetime.utcnow() + timedelta(days=application.grace_period_days)
            ).strftime("%B %d, %Y")
            data["grace_period_days"] = application.grace_period_days

        elif reminder_type == ReminderType.AUTO_ARCHIVE_WARNING:
            data["archive_date"] = (
                application.archive_scheduled_date.strftime("%B %d, %Y")
                if application.archive_scheduled_date
                else "Soon"
            )
            data["days_until_archive"] = (
                (application.archive_scheduled_date - datetime.utcnow()).days
                if application.archive_scheduled_date
                else 0
            )

        return data

    def _get_email_template(self, reminder_type: ReminderType) -> EmailTemplate:
        """Map reminder type to email template"""
        mapping = {
            ReminderType.DEADLINE_30_DAYS: EmailTemplate.DEADLINE_REMINDER,
            ReminderType.DEADLINE_14_DAYS: EmailTemplate.DEADLINE_REMINDER,
            ReminderType.DEADLINE_7_DAYS: EmailTemplate.DEADLINE_REMINDER,
            ReminderType.DEADLINE_1_DAY: EmailTemplate.DEADLINE_REMINDER,
            ReminderType.GRACE_PERIOD_START: EmailTemplate.GRACE_PERIOD_NOTIFICATION,
            ReminderType.AUTO_ARCHIVE_WARNING: EmailTemplate.AUTO_ARCHIVE_WARNING,
            ReminderType.FOLLOW_UP: EmailTemplate.FOLLOW_UP_REMINDER,
        }

        return mapping.get(reminder_type, EmailTemplate.DEADLINE_REMINDER)

    def _get_email_subject(
        self, application: JobApplication, reminder_type: ReminderType
    ) -> str:
        """Generate email subject based on reminder type"""
        subjects = {
            ReminderType.DEADLINE_30_DAYS: f" Application Deadline in 30 Days - {application.company} ({application.role})",
            ReminderType.DEADLINE_14_DAYS: f" Application Deadline in 2 Weeks - {application.company} ({application.role})",
            ReminderType.DEADLINE_7_DAYS: f" Application Deadline in 1 Week - {application.company} ({application.role})",
            ReminderType.DEADLINE_1_DAY: f" Application Deadline Tomorrow - {application.company} ({application.role})",
            ReminderType.GRACE_PERIOD_START: f" Grace Period Started - {application.company} ({application.role})",
            ReminderType.AUTO_ARCHIVE_WARNING: f" Auto-Archive Warning - {application.company} ({application.role})",
            ReminderType.FOLLOW_UP: f" Follow-up Suggestion - {application.company} ({application.role})",
        }

        return subjects.get(
            reminder_type,
            f"Application Update - {application.company} ({application.role})",
        )

    def _parse_reminder_type(self, reminder_string: str) -> ReminderType:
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
