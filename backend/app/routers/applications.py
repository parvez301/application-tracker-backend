"""
Applications Router - Clean API endpoints following SOLID principles
Follows Single Responsibility and Dependency Inversion principles
"""

import logging
from typing import List, Optional

from app.core.dependency_injection import get_application_service
from app.core.exceptions import (ApplicationBusinessError,
                                 ApplicationNotFoundError,
                                 CoverLetterGenerationError, WorkflowError)
from app.schemas import CoverLetterResponse
from app.schemas import JobApplication as JobApplicationSchema
from app.schemas import (JobApplicationCreate, JobApplicationList,
                         JobApplicationStatusUpdate, JobApplicationUpdate)
from app.services.application_service import ApplicationService
from fastapi import APIRouter, Depends, HTTPException, Query, status

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/applications", tags=["applications"])


@router.post(
    "/", response_model=JobApplicationSchema, status_code=status.HTTP_201_CREATED
)
async def create_application(
    application: JobApplicationCreate,
    service: ApplicationService = Depends(get_application_service),
) -> JobApplicationSchema:
    """
    Create a new job application with AI-generated cover letter.

    This endpoint handles the complete application creation process:
    - Validates input data
    - Generates cover letter using AI
    - Starts Temporal workflow for application tracking
    - Saves to database
    """
    try:
        # import pdb; pdb.set_trace()
        logger.info(
            f"Creating application for {application.company} - {application.role}"
        )

        db_application = await service.create_application(application)
        return JobApplicationSchema(**db_application.model_dump())

    except ApplicationBusinessError as e:
        logger.error(f"Business logic error: {e.message}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)

    except CoverLetterGenerationError as e:
        logger.error(f"Cover letter generation failed: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=e.message
        )

    except WorkflowError as e:
        logger.error(f"Workflow error: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=e.message
        )

    except Exception as e:
        logger.error(f"Unexpected error creating application: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error occurred",
        )


@router.get("/", response_model=JobApplicationList)
async def list_applications(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Number of records to return"),
    status_filter: Optional[str] = Query(None, description="Filter by status"),
    company_search: Optional[str] = Query(None, description="Search by company name"),
    archived: Optional[bool] = Query(None, description="Filter by archived status"),
    service: ApplicationService = Depends(get_application_service),
) -> JobApplicationList:
    """
    List job applications with pagination and filtering.

    Supports:
    - Pagination with skip/limit
    - Status filtering
    - Company/role search
    - Archived status filtering
    """
    try:
        applications, total = await service.list_applications(
            skip=skip,
            limit=limit,
            status_filter=status_filter,
            company_search=company_search,
            archived=archived,
        )

        schema_applications = [
            JobApplicationSchema(**app.model_dump()) for app in applications
        ]

        return JobApplicationList(
            applications=schema_applications,
            total=total,
            page=skip // limit + 1,
            per_page=limit,
        )

    except Exception as e:
        logger.error(f"Error listing applications: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve applications",
        )


@router.get("/{application_id}", response_model=JobApplicationSchema)
async def get_application(
    application_id: str, service: ApplicationService = Depends(get_application_service)
) -> JobApplicationSchema:
    """
    Get a specific job application by ID.
    """
    try:
        application = await service.get_application(application_id)
        return JobApplicationSchema(**application.model_dump())

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)

    except Exception as e:
        logger.error(f"Error retrieving application {application_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve application",
        )


@router.put("/{application_id}", response_model=JobApplicationSchema)
async def update_application(
    application_id: str,
    application_update: JobApplicationUpdate,
    service: ApplicationService = Depends(get_application_service),
) -> JobApplicationSchema:
    """
    Update a job application.
    """
    try:
        updated_application = await service.update_application(
            application_id, application_update
        )
        return JobApplicationSchema(**updated_application.model_dump())

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)

    except Exception as e:
        logger.error(f"Error updating application {application_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update application",
        )


@router.put("/{application_id}/status", response_model=JobApplicationSchema)
async def update_application_status(
    application_id: str,
    status_update: JobApplicationStatusUpdate,
    service: ApplicationService = Depends(get_application_service),
) -> JobApplicationSchema:
    """
    Update application status and signal Temporal workflow.
    """
    try:
        updated_application = await service.update_application_status(
            application_id, status_update
        )
        return JobApplicationSchema(**updated_application.model_dump())

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)

    except WorkflowError as e:
        logger.error(f"Workflow error updating status: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=e.message
        )

    except Exception as e:
        logger.error(f"Error updating application status {application_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update application status",
        )


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_application(
    application_id: str, service: ApplicationService = Depends(get_application_service)
) -> None:
    """
    Delete a job application and terminate its workflow.
    """
    try:
        await service.delete_application(application_id)

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)

    except WorkflowError as e:
        logger.warning(
            f"Workflow termination failed but continuing with deletion: {e.message}"
        )
        # Continue with deletion even if workflow termination fails

    except Exception as e:
        logger.error(f"Error deleting application {application_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete application",
        )


@router.get("/{application_id}/cover-letter", response_model=CoverLetterResponse)
async def get_cover_letter(
    application_id: str, service: ApplicationService = Depends(get_application_service)
) -> CoverLetterResponse:
    """
    Get the cover letter for an application.
    """
    try:
        application = await service.get_application(application_id)

        if not application.cover_letter:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Cover letter not found for this application",
            )

        return CoverLetterResponse(
            cover_letter=application.cover_letter, generated_at=application.created_at
        )

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)

    except HTTPException:
        raise  # Re-raise HTTP exceptions

    except Exception as e:
        logger.error(f"Error retrieving cover letter for {application_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve cover letter",
        )


@router.post(
    "/{application_id}/regenerate-cover-letter", response_model=CoverLetterResponse
)
async def regenerate_cover_letter(
    application_id: str, service: ApplicationService = Depends(get_application_service)
) -> CoverLetterResponse:
    """
    Regenerate the cover letter for an application.
    """
    try:
        from datetime import datetime

        new_cover_letter = await service.regenerate_cover_letter(application_id)

        return CoverLetterResponse(
            cover_letter=new_cover_letter, generated_at=datetime.utcnow()
        )

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)

    except CoverLetterGenerationError as e:
        logger.error(f"Cover letter regeneration failed: {e.message}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=e.message
        )

    except Exception as e:
        logger.error(f"Error regenerating cover letter for {application_id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to regenerate cover letter",
        )


@router.get("/{application_id}/workflow-status")
async def get_workflow_status(
    application_id: str, service: ApplicationService = Depends(get_application_service)
):
    """
    Get the current Temporal workflow status for an application.
    """
    try:
        workflow_status = await service.get_workflow_status(application_id)
        return workflow_status

    except ApplicationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)

    except Exception as e:
        logger.error(f"Error getting workflow status for {application_id}: {str(e)}")
        # For workflow status, return partial information rather than failing
        return {
            "application_id": application_id,
            "error": "Failed to retrieve workflow status",
            "details": str(e),
        }
