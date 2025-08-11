"""
Dependency Injection Container
Follows Dependency Inversion Principle - high-level modules don't depend on low-level modules.
Both depend on abstractions.
"""

from functools import lru_cache

from app.core.interfaces import (ICoverLetterService, IEmailService,
                                 IReminderService, IWorkflowService)
from app.services.application_service import ApplicationService
from app.services.gemini_service import GeminiService
from app.services.mailgun_service import MailgunEmailService
from app.services.reminder_service import ReminderService
from app.services.temporal_client import TemporalService


class DIContainer:
    """Simple dependency injection container."""

    def __init__(self):
        self._services = {}
        self._setup_services()

    def _setup_services(self):
        """Setup all service dependencies."""
        # Core services (implementations of interfaces)
        self._services[ICoverLetterService] = GeminiService()
        self._services[IWorkflowService] = TemporalService()
        self._services[IEmailService] = MailgunEmailService()
        self._services[IReminderService] = ReminderService(
            email_service=self._services[IEmailService]
        )

        # Business services
        self._services[ApplicationService] = ApplicationService(
            cover_letter_service=self._services[ICoverLetterService],
            workflow_service=self._services[IWorkflowService],
        )

    def get(self, service_type):
        """Get service instance by type."""
        return self._services.get(service_type)


# Global container instance
@lru_cache()
def get_container() -> DIContainer:
    """Get singleton DI container."""
    return DIContainer()


# Convenience functions for FastAPI dependency injection
def get_application_service() -> ApplicationService:
    """Get ApplicationService instance for FastAPI dependency injection."""
    return get_container().get(ApplicationService)


def get_cover_letter_service() -> ICoverLetterService:
    """Get CoverLetterService instance for FastAPI dependency injection."""
    return get_container().get(ICoverLetterService)


def get_workflow_service() -> IWorkflowService:
    """Get WorkflowService instance for FastAPI dependency injection."""
    return get_container().get(IWorkflowService)


def get_email_service() -> IEmailService:
    """Get EmailService instance for FastAPI dependency injection."""
    return get_container().get(IEmailService)


def get_reminder_service() -> IReminderService:
    """Get ReminderService instance for FastAPI dependency injection."""
    return get_container().get(IReminderService)
