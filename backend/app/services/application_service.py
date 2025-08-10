"""
Application Service - Business logic for job application operations
Follows Single Responsibility Principle and Dependency Inversion Principle
"""
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
import uuid
import logging
from beanie import PydanticObjectId

from app.models.job_application import JobApplication, ApplicationStatus
from app.schemas import JobApplicationCreate, JobApplicationUpdate, JobApplicationStatusUpdate
from app.core.interfaces import ICoverLetterService, IWorkflowService
from app.core.exceptions import ApplicationNotFoundError, ApplicationBusinessError
from app.utils.timezone import TimezoneUtil

logger = logging.getLogger(__name__)


class ApplicationService:
    """
    Handles all business logic for job applications.
    Depends on abstractions (interfaces) rather than concrete implementations.
    """
    
    def __init__(
        self, 
        cover_letter_service: ICoverLetterService,
        workflow_service: IWorkflowService
    ):
        self._cover_letter_service = cover_letter_service
        self._workflow_service = workflow_service
    
    async def create_application(self, application_data: JobApplicationCreate) -> JobApplication:
        """
        Create a new job application with cover letter generation and workflow initialization.
        
        Args:
            application_data: Application creation data
            
        Returns:
            Created JobApplication instance
            
        Raises:
            ApplicationBusinessError: If creation fails
        """
        try:
            logger.info(f"Creating application for {application_data.company} - {application_data.role}")
            logger.info(f"Application data received: {application_data.model_dump()}")
            
            # Generate unique workflow ID
            workflow_id = self._generate_workflow_id()
            
            # Generate cover letter
            cover_letter = await self._cover_letter_service.generate_cover_letter(
                company=application_data.company,
                role=application_data.role,
                job_description=application_data.job_description,
                resume_content=application_data.resume_content
            )
            
            # Process deadline with timezone conversion
            processed_deadline = self._process_deadline(
                application_data.deadline, 
                application_data.user_timezone
            )
            
            # Create application entity
            application = JobApplication(
                company=application_data.company,
                role=application_data.role,
                job_description=application_data.job_description,
                resume_content=application_data.resume_content,
                user_email=application_data.user_email,
                user_phone=application_data.user_phone,
                user_timezone=application_data.user_timezone,
                deadline=processed_deadline,
                workflow_id=workflow_id,
                cover_letter=cover_letter,
                status=ApplicationStatus.APPLIED.value,
                reminder_preferences=application_data.reminder_preferences or {}
            )
            
            # Save to database
            await application.insert()
            
            # Start workflow
            workflow_data = self._prepare_workflow_data(application)
            actual_workflow_id = await self._workflow_service.start_application_workflow(workflow_data)
            
            # Update workflow ID if changed
            if actual_workflow_id != workflow_id:
                application.workflow_id = actual_workflow_id
                await application.save()
            
            logger.info(f"Successfully created application {application.id}")
            return application
            
        except Exception as e:
            logger.error(f"Failed to create application: {str(e)}")
            raise ApplicationBusinessError(f"Failed to create application: {str(e)}")
    
    async def get_application(self, application_id: str) -> JobApplication:
        """
        Get an application by ID.
        
        Args:
            application_id: Application ID
            
        Returns:
            JobApplication instance
            
        Raises:
            ApplicationNotFoundError: If application not found
        """
        try:
            application = await JobApplication.get(PydanticObjectId(application_id))
            if not application:
                raise ApplicationNotFoundError(f"Application {application_id} not found")
            return application
        except ValueError:
            raise ApplicationNotFoundError(f"Invalid application ID format: {application_id}")
    
    async def update_application(
        self, 
        application_id: str, 
        update_data: JobApplicationUpdate
    ) -> JobApplication:
        """
        Update an existing application.
        
        Args:
            application_id: Application ID
            update_data: Update data
            
        Returns:
            Updated JobApplication instance
        """
        application = await self.get_application(application_id)
        
        # Apply updates
        update_dict = update_data.dict(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(application, field, value)
        
        application.updated_at = datetime.utcnow()
        await application.save()
        
        logger.info(f"Updated application {application_id}")
        return application
    
    async def update_application_status(
        self, 
        application_id: str, 
        status_update: JobApplicationStatusUpdate
    ) -> JobApplication:
        """
        Update application status and notify workflow.
        
        Args:
            application_id: Application ID
            status_update: Status update data
            
        Returns:
            Updated JobApplication instance
        """
        application = await self.get_application(application_id)
        
        # Signal workflow about status change
        await self._workflow_service.signal_status_update(
            application.workflow_id,
            status_update.status.value
        )
        
        # Update database
        await application.update_status(status_update.status.value)
        
        logger.info(f"Updated application {application_id} status to {status_update.status.value}")
        return application
    
    async def delete_application(self, application_id: str) -> None:
        """
        Delete an application and terminate its workflow.
        
        Args:
            application_id: Application ID
        """
        application = await self.get_application(application_id)
        
        # Terminate workflow
        await self._workflow_service.terminate_workflow(
            application.workflow_id,
            "Application deleted by user"
        )
        
        # Delete from database
        await application.delete()
        
        logger.info(f"Deleted application {application_id}")
    
    async def list_applications(
        self,
        skip: int = 0,
        limit: int = 100,
        status_filter: Optional[str] = None,
        company_search: Optional[str] = None,
        archived: Optional[bool] = None
    ) -> Tuple[List[JobApplication], int]:
        """
        List applications with filtering and pagination.
        
        Returns:
            Tuple of (applications_list, total_count)
        """
        # Build query filters
        query_filters = self._build_query_filters(status_filter, archived)
        
        # Base query
        query = JobApplication.find(query_filters)
        
        # Add search if provided
        if company_search:
            query = JobApplication.find({
                **query_filters,
                "$or": [
                    {"company": {"$regex": company_search, "$options": "i"}},
                    {"role": {"$regex": company_search, "$options": "i"}}
                ]
            })
        
        # Get total count
        total = await query.count()
        
        # Apply pagination and sorting
        applications = await query.sort([("created_at", -1)]).skip(skip).limit(limit).to_list()
        
        return applications, total
    
    async def regenerate_cover_letter(self, application_id: str) -> str:
        """
        Regenerate cover letter for an application.
        
        Args:
            application_id: Application ID
            
        Returns:
            New cover letter content
        """
        application = await self.get_application(application_id)
        
        # Generate new cover letter
        new_cover_letter = await self._cover_letter_service.generate_cover_letter(
            company=application.company,
            role=application.role,
            job_description=application.job_description,
            resume_content=application.resume_content
        )
        
        # Update application
        application.cover_letter = new_cover_letter
        application.updated_at = datetime.utcnow()
        await application.save()
        
        logger.info(f"Regenerated cover letter for application {application_id}")
        return new_cover_letter
    
    async def get_workflow_status(self, application_id: str) -> Dict[str, Any]:
        """Get workflow status for an application."""
        application = await self.get_application(application_id)
        
        try:
            workflow_status = await self._workflow_service.query_workflow_status(application.workflow_id)
            return {
                "application_id": application_id,
                "workflow_id": application.workflow_id,
                "workflow_status": workflow_status,
                "database_status": application.status
            }
        except Exception as e:
            return {
                "application_id": application_id,
                "workflow_id": application.workflow_id,
                "error": str(e),
                "database_status": application.status
            }
    
    def _generate_workflow_id(self) -> str:
        """Generate a unique workflow ID."""
        return f"application-{str(uuid.uuid4())}"
    
    def _calculate_default_deadline(self) -> datetime:
        """Calculate default application deadline (4 weeks from now)."""
        return datetime.utcnow() + timedelta(weeks=4)
    
    def _process_deadline(self, deadline: Optional[datetime], user_timezone: str) -> datetime:
        """
        Process deadline with timezone conversion.
        
        Args:
            deadline: User-provided deadline (naive datetime in user's local time)
            user_timezone: User's timezone string
            
        Returns:
            datetime: Deadline converted to UTC
        """
        if deadline is None:
            return self._calculate_default_deadline()
        
        # Convert the user's local deadline to UTC for storage
        try:
            utc_deadline = TimezoneUtil.convert_local_to_utc(deadline, user_timezone)
            logger.info(f"Converted deadline from {deadline} ({user_timezone}) to {utc_deadline} (UTC)")
            return utc_deadline
        except Exception as e:
            logger.warning(f"Failed to convert deadline timezone: {str(e)}, using as-is")
            return deadline
    
    def _prepare_workflow_data(self, application: JobApplication) -> Dict[str, Any]:
        """Prepare data for workflow initialization."""
        return {
            "id": str(application.id),
            "company": application.company,
            "role": application.role,
            "deadline": application.deadline.isoformat(),
            "status": application.status
        }
    
    def _build_query_filters(
        self, 
        status_filter: Optional[str], 
        archived: Optional[bool]
    ) -> Dict[str, Any]:
        """Build MongoDB query filters."""
        filters = {}
        
        if status_filter:
            filters["status"] = status_filter
        
        if archived is not None:
            filters["archived"] = archived
            
        return filters