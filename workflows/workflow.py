"""
Enhanced Application Workflow with Advanced Reminder System
Supports multiple reminder intervals, grace periods, and auto-archiving
"""

import asyncio
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from temporalio import workflow


@workflow.defn
class EnhancedApplicationWorkflow:
    def __init__(self) -> None:
        self._current_status: str = "Applied"
        self._application_data: Dict[str, Any] = {}
        self._reminders_sent: List[str] = []
        self._grace_period_active: bool = False
        self._archived: bool = False
        self._workflow_complete: bool = False
        self._reminder_preferences: Dict[str, Any] = {}

    @workflow.run
    async def run(self, application_data: Dict[str, Any]) -> str:
        """Enhanced workflow execution with comprehensive reminder system"""
        self._application_data = application_data
        self._current_status = application_data.get("status", "Applied")
        self._reminder_preferences = application_data.get(
            "reminder_preferences",
            {
                "email_enabled": True,
                "reminder_intervals": [30, 14, 7],
                "grace_period_days": 7,
                "auto_archive_after_days": 90,
                "follow_up_enabled": True,
                "follow_up_intervals": [7, 14],
            },
        )

        application_id = application_data["id"]

        # Log workflow start
        await workflow.execute_activity(
            "log_workflow_event",
            args=[
                application_id,
                "Enhanced workflow started",
                f"Company: {application_data['company']}, Role: {application_data['role']}",
            ],
            start_to_close_timeout=timedelta(minutes=1),
        )

        # Generate cover letter
        try:
            await workflow.execute_activity(
                "generate_cover_letter",
                args=[application_id],
                start_to_close_timeout=timedelta(minutes=2),
            )
        except Exception as e:
            await workflow.execute_activity(
                "log_workflow_event",
                args=[application_id, "Cover letter generation failed", str(e)],
                start_to_close_timeout=timedelta(minutes=1),
            )

        # Parse deadline
        deadline = datetime.fromisoformat(
            application_data["deadline"].replace("Z", "+00:00")
        )

        # Main workflow loop with enhanced reminder system
        while not self._workflow_complete and not self._archived:
            try:
                current_time = workflow.now()

                # Phase 1: Pre-deadline reminders
                if current_time < deadline:
                    await self._handle_pre_deadline_phase(
                        application_id, deadline, current_time
                    )

                # Phase 2: Grace period (post-deadline)
                elif not self._grace_period_active:
                    await self._start_grace_period_phase(
                        application_id, deadline, current_time
                    )

                # Phase 3: Grace period active
                elif self._grace_period_active:
                    await self._handle_grace_period_phase(
                        application_id, deadline, current_time
                    )

                # Phase 4: Auto-archiving check
                await self._check_auto_archiving(application_id, current_time)

                # Small delay to prevent tight loops
                await asyncio.sleep(0.1)

            except Exception as e:
                await workflow.execute_activity(
                    "log_workflow_event",
                    args=[application_id, "Workflow error", str(e)],
                    start_to_close_timeout=timedelta(minutes=1),
                )
                break

        # Workflow completion
        await workflow.execute_activity(
            "log_workflow_event",
            args=[
                application_id,
                "Enhanced workflow completed",
                f"Final status: {self._current_status}",
            ],
            start_to_close_timeout=timedelta(minutes=1),
        )

        return f"Enhanced workflow completed for {application_data['company']} - {application_data['role']} with status: {self._current_status}"

    async def _handle_pre_deadline_phase(
        self, application_id: str, deadline: datetime, current_time: datetime
    ) -> None:
        """Handle pre-deadline reminder phase"""
        if not self._reminder_preferences.get("email_enabled", True):
            return

        intervals = self._reminder_preferences.get("reminder_intervals", [30, 14, 7])

        for interval in sorted(intervals, reverse=True):  # Start with largest interval
            reminder_key = f"deadline_{interval}_days"

            if reminder_key in self._reminders_sent:
                continue

            reminder_time = deadline - timedelta(days=interval)

            if current_time >= reminder_time:
                # Send reminder
                success = await workflow.execute_activity(
                    "send_deadline_reminder",
                    args=[application_id],
                    start_to_close_timeout=timedelta(minutes=2),
                )

                if success:
                    self._reminders_sent.append(reminder_key)
                    await workflow.execute_activity(
                        "log_workflow_event",
                        args=[application_id, f"Sent {interval}-day deadline reminder"],
                        start_to_close_timeout=timedelta(minutes=1),
                    )
                break

        # Wait until next reminder or deadline
        next_reminder_time = self._get_next_reminder_time(deadline, current_time)
        if next_reminder_time:
            wait_time = next_reminder_time - current_time
            await workflow.wait_condition(
                lambda: self._workflow_complete, timeout=wait_time
            )

    async def _start_grace_period_phase(
        self, application_id: str, deadline: datetime, current_time: datetime
    ) -> None:
        """Start grace period after deadline passes"""
        if self._current_status in ["Offer", "Rejected", "Withdrawn"]:
            self._workflow_complete = True
            return

        # Start grace period
        await workflow.execute_activity(
            "start_grace_period",
            args=[application_id],
            start_to_close_timeout=timedelta(minutes=1),
        )

        # Send grace period notification
        if self._reminder_preferences.get("email_enabled", True):
            await workflow.execute_activity(
                "send_grace_period_notification",
                args=[application_id],
                start_to_close_timeout=timedelta(minutes=2),
            )

        self._grace_period_active = True
        self._reminders_sent.append("grace_period_start")

        await workflow.execute_activity(
            "log_workflow_event",
            args=[application_id, "Grace period started"],
            start_to_close_timeout=timedelta(minutes=1),
        )

    async def _handle_grace_period_phase(
        self, application_id: str, deadline: datetime, current_time: datetime
    ) -> None:
        """Handle grace period with follow-up reminders"""
        grace_period_days = self._reminder_preferences.get("grace_period_days", 7)
        grace_end = deadline + timedelta(days=grace_period_days)

        # Send follow-up reminders during grace period
        if self._reminder_preferences.get("follow_up_enabled", True):
            follow_up_intervals = self._reminder_preferences.get(
                "follow_up_intervals", [7, 14]
            )

            for interval in sorted(follow_up_intervals):
                follow_up_key = f"follow_up_{interval}_days"

                if follow_up_key in self._reminders_sent:
                    continue

                follow_up_time = deadline + timedelta(days=interval)

                if current_time >= follow_up_time and current_time < grace_end:
                    await workflow.execute_activity(
                        "send_follow_up_reminder",
                        args=[application_id],
                        start_to_close_timeout=timedelta(minutes=2),
                    )

                    self._reminders_sent.append(follow_up_key)
                    break

        # Check if grace period ended
        if current_time >= grace_end:
            if self._current_status in ["Applied", "Interview"]:
                # Send final archive warning
                await workflow.execute_activity(
                    "send_archive_warning",
                    args=[application_id],
                    start_to_close_timeout=timedelta(minutes=2),
                )

                # Wait a bit for user response before archiving
                await workflow.wait_condition(
                    lambda: self._workflow_complete,
                    timeout=timedelta(days=3),  # 3-day final warning
                )

                if not self._workflow_complete:
                    await self._archive_application(application_id)
            else:
                self._workflow_complete = True

    async def _check_auto_archiving(
        self, application_id: str, current_time: datetime
    ) -> None:
        """Check if application needs auto-archiving based on inactivity"""
        auto_archive_days = self._reminder_preferences.get(
            "auto_archive_after_days", 90
        )
        created_time = datetime.fromisoformat(
            self._application_data["created_at"].replace("Z", "+00:00")
        )

        if current_time > created_time + timedelta(days=auto_archive_days):
            if self._current_status in ["Applied", "Interview"]:
                await self._archive_application(
                    application_id, "Auto-archived due to extended inactivity"
                )

    async def _archive_application(
        self, application_id: str, reason: str = "Auto-archived after grace period"
    ) -> None:
        """Archive the application"""
        try:
            await workflow.execute_activity(
                "archive_application",
                args=[application_id, reason],
                start_to_close_timeout=timedelta(minutes=1),
            )

            self._archived = True
            self._current_status = "Archived"

            await workflow.execute_activity(
                "log_workflow_event",
                args=[application_id, "Application archived", reason],
                start_to_close_timeout=timedelta(minutes=1),
            )

        except Exception as e:
            await workflow.execute_activity(
                "log_workflow_event",
                args=[application_id, "Archiving failed", str(e)],
                start_to_close_timeout=timedelta(minutes=1),
            )

    def _get_next_reminder_time(
        self, deadline: datetime, current_time: datetime
    ) -> Optional[datetime]:
        """Calculate next reminder time"""
        intervals = self._reminder_preferences.get("reminder_intervals", [30, 14, 7])

        for interval in sorted(intervals):
            reminder_key = f"deadline_{interval}_days"
            if reminder_key not in self._reminders_sent:
                reminder_time = deadline - timedelta(days=interval)
                if reminder_time > current_time:
                    return reminder_time

        # If no more reminders, return deadline
        if current_time < deadline:
            return deadline

        return None

    @workflow.signal
    async def status_update(self, new_status: str) -> None:
        """Handle status updates from external system"""
        old_status = self._current_status
        self._current_status = new_status

        application_id = self._application_data["id"]

        # Update status in database
        await workflow.execute_activity(
            "update_application_status",
            args=[application_id, new_status],
            start_to_close_timeout=timedelta(minutes=1),
        )

        await workflow.execute_activity(
            "log_workflow_event",
            args=[
                application_id,
                "Status updated",
                f"From {old_status} to {new_status}",
            ],
            start_to_close_timeout=timedelta(minutes=1),
        )

        # Check if this is a final status
        if new_status in ["Offer", "Rejected", "Withdrawn", "Archived"]:
            self._workflow_complete = True

    @workflow.signal
    async def update_reminder_preferences(self, preferences: Dict[str, Any]) -> None:
        """Update reminder preferences during workflow execution"""
        self._reminder_preferences.update(preferences)

        application_id = self._application_data["id"]
        await workflow.execute_activity(
            "log_workflow_event",
            args=[application_id, "Reminder preferences updated", str(preferences)],
            start_to_close_timeout=timedelta(minutes=1),
        )

    @workflow.query
    def get_status(self) -> Dict[str, Any]:
        """Query current workflow status"""
        return {
            "current_status": self._current_status,
            "reminders_sent": self._reminders_sent,
            "grace_period_active": self._grace_period_active,
            "archived": self._archived,
            "workflow_complete": self._workflow_complete,
            "application_data": self._application_data,
            "reminder_preferences": self._reminder_preferences,
        }

    @workflow.query
    def get_reminder_history(self) -> List[str]:
        """Query reminder history"""
        return self._reminders_sent.copy()


@workflow.defn
class BulkReminderWorkflow:
    """Workflow for processing bulk reminders across all applications"""

    @workflow.run
    async def run(self) -> Dict[str, Any]:
        """Process bulk reminders for all applications"""

        # Process reminders
        reminder_results = await workflow.execute_activity(
            "bulk_process_reminders", start_to_close_timeout=timedelta(minutes=10)
        )

        # Process auto-archiving
        archiving_results = await workflow.execute_activity(
            "bulk_process_archiving", start_to_close_timeout=timedelta(minutes=10)
        )

        return {
            "timestamp": workflow.now().isoformat(),
            "reminder_results": reminder_results,
            "archiving_results": archiving_results,
        }
