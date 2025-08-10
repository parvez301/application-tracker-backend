"""
Temporal Service - Implementation of IWorkflowService
Follows Interface Segregation Principle and Single Responsibility Principle
"""
from temporalio.client import Client
import os
import asyncio
import logging
from typing import Optional, Dict, Any
import uuid

from app.core.interfaces import IWorkflowService
from app.core.exceptions import WorkflowError

logger = logging.getLogger(__name__)


class TemporalService(IWorkflowService):
    """
    Temporal workflow service implementation.
    Handles all workflow-related operations in a clean, testable way.
    """
    
    def __init__(self):
        self._client: Optional[Client] = None
        self._temporal_host = os.getenv("TEMPORAL_HOST", "localhost:7233")
        logger.info(f"TemporalService configured for host: {self._temporal_host}")
    
    async def _get_client(self) -> Client:
        """
        Get or create Temporal client connection.
        Lazy initialization with connection caching.
        """
        if self._client is None:
            try:
                self._client = await Client.connect(self._temporal_host)
                logger.info("Successfully connected to Temporal server")
            except Exception as e:
                logger.error(f"Failed to connect to Temporal: {str(e)}")
                raise WorkflowError(f"Failed to connect to Temporal: {str(e)}")
        
        return self._client
    
    async def start_application_workflow(self, application_data: Dict[str, Any]) -> str:
        """
        Start a new application workflow.
        
        Args:
            application_data: Application data for the workflow
            
        Returns:
            Workflow ID of the started workflow
            
        Raises:
            WorkflowError: If workflow start fails
        """
        try:
            client = await self._get_client()
            workflow_id = self._generate_workflow_id(application_data['id'])
            
            logger.info(f"Starting workflow {workflow_id} for application {application_data['id']}")
            
            handle = await client.start_workflow(
                "ApplicationWorkflow",
                application_data,
                id=workflow_id,
                task_queue="application-task-queue",
            )
            
            logger.info(f"Successfully started workflow {workflow_id}")
            return workflow_id
            
        except Exception as e:
            logger.error(f"Failed to start workflow: {str(e)}")
            raise WorkflowError(f"Failed to start workflow: {str(e)}")
    
    async def signal_status_update(self, workflow_id: str, new_status: str) -> None:
        """
        Send a status update signal to the workflow.
        
        Args:
            workflow_id: ID of the workflow to signal
            new_status: New status to send
            
        Raises:
            WorkflowError: If signaling fails
        """
        try:
            client = await self._get_client()
            handle = client.get_workflow_handle(workflow_id)
            
            logger.info(f"Sending status update to workflow {workflow_id}: {new_status}")
            await handle.signal("status_update", new_status)
            
        except Exception as e:
            logger.error(f"Failed to signal workflow {workflow_id}: {str(e)}")
            raise WorkflowError(f"Failed to signal workflow: {str(e)}")
    
    async def query_workflow_status(self, workflow_id: str) -> Dict[str, Any]:
        """
        Query the current status of a workflow.
        
        Args:
            workflow_id: ID of the workflow to query
            
        Returns:
            Workflow status information
            
        Raises:
            WorkflowError: If query fails
        """
        try:
            client = await self._get_client()
            handle = client.get_workflow_handle(workflow_id)
            
            logger.info(f"Querying workflow status for {workflow_id}")
            status = await handle.query("get_status")
            
            return status if isinstance(status, dict) else {"status": status}
            
        except Exception as e:
            logger.error(f"Failed to query workflow {workflow_id}: {str(e)}")
            # Don't raise error for status queries - return error info instead
            return {"error": str(e), "workflow_id": workflow_id}
    
    async def terminate_workflow(self, workflow_id: str, reason: str = "Application deleted") -> None:
        """
        Terminate a workflow.
        
        Args:
            workflow_id: ID of the workflow to terminate
            reason: Reason for termination
            
        Raises:
            WorkflowError: If termination fails
        """
        try:
            client = await self._get_client()
            handle = client.get_workflow_handle(workflow_id)
            
            logger.info(f"Terminating workflow {workflow_id}: {reason}")
            await handle.terminate(reason)
            
        except Exception as e:
            logger.error(f"Failed to terminate workflow {workflow_id}: {str(e)}")
            raise WorkflowError(f"Failed to terminate workflow: {str(e)}")
    
    def _generate_workflow_id(self, application_id: str) -> str:
        """
        Generate a unique workflow ID for an application.
        
        Args:
            application_id: Application ID
            
        Returns:
            Unique workflow ID
        """
        return f"application-{application_id}-{uuid.uuid4()}"
    
    async def close(self) -> None:
        """Close the Temporal client connection."""
        if self._client:
            await self._client.close()
            self._client = None
            logger.info("Temporal client connection closed")