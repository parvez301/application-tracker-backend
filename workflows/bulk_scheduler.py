"""
Bulk Processing Scheduler
Manages scheduled bulk reminder and archiving workflows
"""
import asyncio
import logging
import os
from datetime import datetime, timedelta
from temporalio.client import Client, WorkflowHandle
from temporalio.common import RetryPolicy

from workflow import BulkReminderWorkflow

logger = logging.getLogger(__name__)


class BulkProcessingScheduler:
    """Manages scheduled bulk processing workflows"""
    
    def __init__(self, client: Client):
        self.client = client
        self.task_queue = "application-task-queue"
    
    async def schedule_hourly_reminders(self) -> WorkflowHandle:
        """Schedule hourly reminder processing"""
        try:
            handle = await self.client.start_workflow(
                BulkReminderWorkflow.run,
                id="bulk-reminder-hourly",
                task_queue=self.task_queue,
                cron_schedule="0 * * * *",  # Every hour
                retry_policy=RetryPolicy(maximum_attempts=3)
            )
            logger.info("Scheduled hourly bulk reminder processing")
            return handle
            
        except Exception as e:
            if "already exists" in str(e).lower():
                logger.info("Bulk reminder workflow already scheduled")
                return self.client.get_workflow_handle("bulk-reminder-hourly")
            else:
                logger.error(f"Failed to schedule bulk reminders: {str(e)}")
                raise
    
    async def schedule_daily_cleanup(self) -> WorkflowHandle:
        """Schedule daily cleanup and archiving"""
        try:
            handle = await self.client.start_workflow(
                BulkReminderWorkflow.run,
                id="bulk-cleanup-daily",
                task_queue=self.task_queue,
                cron_schedule="0 2 * * *",  # Every day at 2 AM
                retry_policy=RetryPolicy(maximum_attempts=3)
            )
            logger.info("Scheduled daily cleanup and archiving")
            return handle
            
        except Exception as e:
            if "already exists" in str(e).lower():
                logger.info("Daily cleanup workflow already scheduled")
                return self.client.get_workflow_handle("bulk-cleanup-daily")
            else:
                logger.error(f"Failed to schedule daily cleanup: {str(e)}")
                raise
    
    async def trigger_immediate_processing(self) -> dict:
        """Trigger immediate bulk processing"""
        try:
            # Start an immediate bulk processing workflow
            workflow_id = f"bulk-processing-immediate-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            
            handle = await self.client.start_workflow(
                BulkReminderWorkflow.run,
                id=workflow_id,
                task_queue=self.task_queue
            )
            
            # Wait for completion (with timeout)
            result = await asyncio.wait_for(handle.result(), timeout=300)  # 5 minute timeout
            
            logger.info(f"Immediate bulk processing completed: {workflow_id}")
            return result
            
        except asyncio.TimeoutError:
            logger.warning("Bulk processing timed out after 5 minutes")
            return {"error": "Processing timed out"}
        except Exception as e:
            logger.error(f"Failed to trigger immediate processing: {str(e)}")
            return {"error": str(e)}
    
    async def get_processing_status(self) -> dict:
        """Get status of scheduled processing workflows"""
        status = {
            "hourly_reminders": {"status": "unknown"},
            "daily_cleanup": {"status": "unknown"}
        }
        
        try:
            # Check hourly reminders
            hourly_handle = self.client.get_workflow_handle("bulk-reminder-hourly")
            hourly_status = await hourly_handle.describe()
            status["hourly_reminders"] = {
                "status": hourly_status.status.name,
                "workflow_id": "bulk-reminder-hourly",
                "start_time": hourly_status.start_time.isoformat() if hourly_status.start_time else None
            }
            
        except Exception as e:
            status["hourly_reminders"]["error"] = str(e)
        
        try:
            # Check daily cleanup
            daily_handle = self.client.get_workflow_handle("bulk-cleanup-daily")
            daily_status = await daily_handle.describe()
            status["daily_cleanup"] = {
                "status": daily_status.status.name,
                "workflow_id": "bulk-cleanup-daily",
                "start_time": daily_status.start_time.isoformat() if daily_status.start_time else None
            }
            
        except Exception as e:
            status["daily_cleanup"]["error"] = str(e)
        
        return status


async def setup_bulk_processing():
    """Setup bulk processing schedules"""
    
    temporal_host = os.getenv("TEMPORAL_HOST", "localhost:7233")
    
    try:
        client = await Client.connect(temporal_host)
        logger.info(f"Connected to Temporal server at {temporal_host}")
        
        scheduler = BulkProcessingScheduler(client)
        
        # Schedule both workflows
        await scheduler.schedule_hourly_reminders()
        await scheduler.schedule_daily_cleanup()
        
        logger.info("Bulk processing schedules set up successfully")
        
        # Get initial status
        status = await scheduler.get_processing_status()
        logger.info(f"Bulk processing status: {status}")
        
        await client.close()
        return True
        
    except Exception as e:
        logger.error(f"Failed to setup bulk processing: {str(e)}")
        return False


async def main():
    """Main entry point for scheduler setup"""
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger.info("Setting up bulk processing schedules...")
    
    success = await setup_bulk_processing()
    
    if success:
        logger.info("Bulk processing scheduler setup completed successfully")
    else:
        logger.error("Failed to setup bulk processing scheduler")
        exit(1)


if __name__ == "__main__":
    asyncio.run(main())