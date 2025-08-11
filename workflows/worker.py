"""
Enhanced Temporal Worker with comprehensive reminder system
Supports both individual application workflows and bulk processing
"""

import asyncio
import logging
import os
from datetime import timedelta

# Import activities
from activities import (archive_application, bulk_process_archiving,
                        bulk_process_reminders,
                        check_application_needs_archiving,
                        generate_cover_letter,
                        get_next_reminder_for_application, initialize_services,
                        log_workflow_event, send_archive_warning,
                        send_deadline_reminder, send_follow_up_reminder,
                        send_grace_period_notification, start_grace_period,
                        update_application_status)
# Import database connection
from app.database import connect_to_mongo
from basic_workflow import ApplicationWorkflow  # Keep backward compatibility
from temporalio.client import Client
from temporalio.common import RetryPolicy
from temporalio.worker import Worker
# Import workflows
from workflow import BulkReminderWorkflow, EnhancedApplicationWorkflow

logger = logging.getLogger(__name__)


async def run_worker():
    """Run the enhanced Temporal worker with comprehensive activity support"""

    # Initialize database connection
    try:
        await connect_to_mongo()
        logger.info("Successfully connected to MongoDB")
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {str(e)}")
        return

    # Initialize services for activities
    try:
        initialize_services()
        logger.info("Successfully initialized services for Temporal activities")
    except Exception as e:
        logger.error(f"Failed to initialize services: {str(e)}")
        return

    # Connect to Temporal server
    temporal_host = os.getenv("TEMPORAL_HOST", "localhost:7233")

    try:
        client = await Client.connect(temporal_host)
        logger.info(f"Connected to Temporal server at {temporal_host}")
    except Exception as e:
        logger.error(f"Failed to connect to Temporal server: {str(e)}")
        return

    # Configure retry policy for activities
    retry_policy = RetryPolicy(
        initial_interval=timedelta(seconds=1),
        maximum_interval=timedelta(seconds=30),
        maximum_attempts=3,
        backoff_coefficient=2.0,
    )

    # Create worker with enhanced workflows and activities
    worker = Worker(
        client,
        task_queue="application-task-queue",
        workflows=[
            EnhancedApplicationWorkflow,
            BulkReminderWorkflow,
            ApplicationWorkflow,  # Keep backward compatibility
        ],
        activities=[
            # Core workflow activities
            log_workflow_event,
            generate_cover_letter,
            update_application_status,
            # Reminder activities
            send_deadline_reminder,
            send_grace_period_notification,
            send_follow_up_reminder,
            send_archive_warning,
            # Application management activities
            archive_application,
            start_grace_period,
            check_application_needs_archiving,
            get_next_reminder_for_application,
            # Bulk processing activities
            bulk_process_reminders,
            bulk_process_archiving,
        ],
    )

    logger.info("Enhanced Temporal worker started with:")
    logger.info(
        "- Workflows: EnhancedApplicationWorkflow, BulkReminderWorkflow, ApplicationWorkflow"
    )
    logger.info("- Activities: 11 activities including reminder and bulk processing")
    logger.info("- Task Queue: application-task-queue")
    logger.info("- Retry Policy: 3 attempts with exponential backoff")

    # Start the worker
    try:
        await worker.run()
    except KeyboardInterrupt:
        logger.info("Worker shutdown requested")
    except Exception as e:
        logger.error(f"Worker error: {str(e)}")
    finally:
        await client.close()
        logger.info("Temporal client connection closed")


async def schedule_bulk_processing(client: Client):
    """Schedule periodic bulk processing workflows"""

    try:
        # Schedule bulk reminder processing every hour
        await client.start_workflow(
            BulkReminderWorkflow.run,
            id="bulk-reminder-processor",
            task_queue="application-task-queue",
            cron_schedule="0 * * * *",  # Every hour at minute 0
        )
        logger.info("Scheduled bulk reminder processing workflow (hourly)")

    except Exception as e:
        logger.warning(f"Failed to schedule bulk processing: {str(e)}")
        # This might fail if workflow is already running, which is expected


async def main():
    """Main entry point for the enhanced worker"""

    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

    logger.info("Starting Enhanced Job Application Tracker Temporal Worker")

    # Run the worker
    await run_worker()


if __name__ == "__main__":
    asyncio.run(main())
