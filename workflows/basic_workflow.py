import asyncio
from datetime import datetime, timedelta
from typing import Any, Dict
from temporalio import workflow

@workflow.defn
class ApplicationWorkflow:
    def __init__(self) -> None:
        self._current_status: str = "Applied"
        self._application_data: Dict[str, Any] = {}
        self._reminder_sent: bool = False
        self._archived: bool = False
        self._workflow_complete: bool = False

    @workflow.run
    async def run(self, application_data: Dict[str, Any]) -> str:
        """Main workflow execution"""
        self._application_data = application_data
        self._current_status = application_data.get("status", "Applied")
        application_id = application_data["id"]
        
        # Log workflow start (simple activity call)
        await workflow.execute_activity(
            "log_workflow_event",
            args=[application_id, "Workflow started", f"Company: {application_data['company']}, Role: {application_data['role']}"],
            start_to_close_timeout=timedelta(minutes=1)
        )

        # Generate cover letter activity
        try:
            await workflow.execute_activity(
                "generate_cover_letter",
                args=[application_id],
                start_to_close_timeout=timedelta(minutes=2)
            )
            
            await workflow.execute_activity(
                "log_workflow_event",
                args=[application_id, "Cover letter generated"],
                start_to_close_timeout=timedelta(minutes=1)
            )
        except Exception as e:
            await workflow.execute_activity(
                "log_workflow_event",
                args=[application_id, "Cover letter generation failed", str(e)],
                start_to_close_timeout=timedelta(minutes=1)
            )

        # Parse deadline
        deadline = datetime.fromisoformat(application_data["deadline"].replace('Z', '+00:00'))
        
        # Main workflow loop
        while not self._workflow_complete and not self._archived:
            try:
                # Calculate time until deadline reminder (1 day before deadline)
                reminder_time = deadline - timedelta(days=1)
                current_time = workflow.now()
                
                # Wait for status updates or deadline reminder
                if current_time < reminder_time and not self._reminder_sent:
                    # Wait until reminder time or status update
                    time_to_wait = reminder_time - current_time
                    
                    await workflow.wait_condition(
                        lambda: self._workflow_complete,
                        timeout=time_to_wait
                    )
                    
                    # If we reached here due to timeout (not status update), send reminder
                    if not self._workflow_complete and workflow.now() >= reminder_time:
                        await self._send_deadline_reminder(application_id)
                
                # Check if we need to archive after deadline + grace period
                archive_time = deadline + timedelta(weeks=1)  # 1 week grace period
                if workflow.now() >= archive_time and not self._archived:
                    # Check if application is still in pending status
                    if self._current_status in ["Applied", "Interview"]:
                        await self._archive_application(application_id)
                        break
                
                # If deadline has passed but not time to archive, wait for archive time
                if workflow.now() >= deadline and workflow.now() < archive_time:
                    time_to_archive = archive_time - workflow.now()
                    
                    await workflow.wait_condition(
                        lambda: self._workflow_complete or self._archived,
                        timeout=time_to_archive
                    )
                    
                    # If timeout reached and still pending, archive
                    if not self._workflow_complete and not self._archived:
                        if self._current_status in ["Applied", "Interview"]:
                            await self._archive_application(application_id)
                            break
                
                # If we're past deadline and grace period, check status one more time
                if workflow.now() >= archive_time:
                    if self._current_status in ["Applied", "Interview"]:
                        await self._archive_application(application_id)
                        break
                    else:
                        # Application has a final status, workflow can complete
                        self._workflow_complete = True
                
                # Small delay to prevent tight loops
                await asyncio.sleep(0.1)
                
            except Exception as e:
                await workflow.execute_activity(
                    "log_workflow_event",
                    args=[application_id, "Workflow error", str(e)],
                    start_to_close_timeout=timedelta(minutes=1)
                )
                break

        await workflow.execute_activity(
            "log_workflow_event",
            args=[application_id, "Workflow completed", f"Final status: {self._current_status}"],
            start_to_close_timeout=timedelta(minutes=1)
        )

        return f"Application workflow completed for {application_data['company']} - {application_data['role']} with status: {self._current_status}"

    @workflow.signal
    async def status_update(self, new_status: str) -> None:
        """Handle status updates from external system"""
        old_status = self._current_status
        self._current_status = new_status
        
        application_id = self._application_data["id"]
        
        # Update status in database via activity
        await workflow.execute_activity(
            "update_application_status",
            args=[application_id, new_status],
            start_to_close_timeout=timedelta(minutes=1)
        )
        
        await workflow.execute_activity(
            "log_workflow_event",
            args=[application_id, "Status updated", f"From {old_status} to {new_status}"],
            start_to_close_timeout=timedelta(minutes=1)
        )
        
        # Check if this is a final status
        if new_status in ["Offer", "Rejected", "Withdrawn"]:
            self._workflow_complete = True

    @workflow.query
    def get_status(self) -> Dict[str, Any]:
        """Query current workflow status"""
        return {
            "current_status": self._current_status,
            "reminder_sent": self._reminder_sent,
            "archived": self._archived,
            "workflow_complete": self._workflow_complete,
            "application_data": self._application_data
        }

    async def _send_deadline_reminder(self, application_id: str) -> None:
        """Send deadline reminder"""
        if not self._reminder_sent:
            try:
                await workflow.execute_activity(
                    "send_deadline_reminder",
                    args=[application_id],
                    start_to_close_timeout=timedelta(minutes=2)
                )
                
                self._reminder_sent = True
                
                await workflow.execute_activity(
                    "log_workflow_event",
                    args=[application_id, "Deadline reminder sent"],
                    start_to_close_timeout=timedelta(minutes=1)
                )
                
            except Exception as e:
                await workflow.execute_activity(
                    "log_workflow_event",
                    args=[application_id, "Reminder sending failed", str(e)],
                    start_to_close_timeout=timedelta(minutes=1)
                )

    async def _archive_application(self, application_id: str) -> None:
        """Archive the application"""
        try:
            await workflow.execute_activity(
                "archive_application",
                args=[application_id, "Auto-archived after deadline + grace period"],
                start_to_close_timeout=timedelta(minutes=1)
            )
            
            self._archived = True
            self._current_status = "Archived"
            
            await workflow.execute_activity(
                "log_workflow_event",
                args=[application_id, "Application archived"],
                start_to_close_timeout=timedelta(minutes=1)
            )
            
        except Exception as e:
            await workflow.execute_activity(
                "log_workflow_event",
                args=[application_id, "Archiving failed", str(e)],
                start_to_close_timeout=timedelta(minutes=1)
            )