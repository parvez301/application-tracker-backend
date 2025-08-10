from typing import List, Optional, Tuple
from datetime import datetime
from beanie import PydanticObjectId
from pymongo.errors import DuplicateKeyError

from app.core.interfaces import IJobApplicationRepository
from app.models.job_application import JobApplication, ApplicationStatus


class MongoDBJobApplicationRepository(IJobApplicationRepository):
    """MongoDB implementation of job application repository"""
    
    async def create(self, application: JobApplication) -> JobApplication:
        """Create a new job application"""
        try:
            await application.insert()
            return application
        except DuplicateKeyError:
            raise ValueError("Application with this workflow ID already exists")
    
    async def get_by_id(self, application_id: str) -> Optional[JobApplication]:
        """Get application by ID"""
        try:
            obj_id = PydanticObjectId(application_id)
            return await JobApplication.get(obj_id)
        except Exception:
            return None
    
    async def get_by_workflow_id(self, workflow_id: str) -> Optional[JobApplication]:
        """Get application by workflow ID"""
        return await JobApplication.get_by_workflow_id(workflow_id)
    
    async def update(self, application: JobApplication) -> JobApplication:
        """Update an existing application"""
        application.updated_at = datetime.utcnow()
        await application.save()
        return application
    
    async def delete(self, application_id: str) -> bool:
        """Delete an application"""
        try:
            obj_id = PydanticObjectId(application_id)
            application = await JobApplication.get(obj_id)
            if application:
                await application.delete()
                return True
            return False
        except Exception:
            return False
    
    async def list_applications(
        self, 
        skip: int = 0, 
        limit: int = 100,
        status_filter: Optional[str] = None,
        company_search: Optional[str] = None,
        archived: Optional[bool] = None
    ) -> Tuple[List[JobApplication], int]:
        """List applications with pagination and filtering"""
        # Build query filters
        query_filters = {}
        
        if status_filter:
            query_filters["status"] = status_filter
        
        if archived is not None:
            query_filters["archived"] = archived
        
        # Build search query
        if company_search:
            search_query = {
                "$or": [
                    {"company": {"$regex": company_search, "$options": "i"}},
                    {"role": {"$regex": company_search, "$options": "i"}}
                ]
            }
            if query_filters:
                query_filters = {"$and": [query_filters, search_query]}
            else:
                query_filters = search_query
        
        # Get total count
        total = await JobApplication.find(query_filters).count()
        
        # Get paginated results
        applications = await JobApplication.find(query_filters).skip(skip).limit(limit).to_list()
        
        return applications, total
    
    async def update_status(self, application_id: str, new_status: str) -> Optional[JobApplication]:
        """Update application status"""
        application = await self.get_by_id(application_id)
        if application:
            return await application.update_status(new_status)
        return None
    
    async def archive(self, application_id: str) -> Optional[JobApplication]:
        """Archive an application"""
        application = await self.get_by_id(application_id)
        if application:
            return await application.archive()
        return None
