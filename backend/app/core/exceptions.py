"""
Custom exceptions for the application.
Follows the Single Responsibility Principle - each exception has a clear purpose.
"""


class ApplicationBaseError(Exception):
    """Base exception for all application-specific errors."""
    
    def __init__(self, message: str, error_code: str = None):
        self.message = message
        self.error_code = error_code
        super().__init__(message)


class ApplicationNotFoundError(ApplicationBaseError):
    """Raised when a requested application is not found."""
    
    def __init__(self, message: str = "Application not found"):
        super().__init__(message, "APPLICATION_NOT_FOUND")


class ApplicationBusinessError(ApplicationBaseError):
    """Raised when business logic validation fails."""
    
    def __init__(self, message: str):
        super().__init__(message, "BUSINESS_LOGIC_ERROR")


class WorkflowError(ApplicationBaseError):
    """Raised when workflow operations fail."""
    
    def __init__(self, message: str):
        super().__init__(message, "WORKFLOW_ERROR")


class CoverLetterGenerationError(ApplicationBaseError):
    """Raised when cover letter generation fails."""
    
    def __init__(self, message: str):
        super().__init__(message, "COVER_LETTER_ERROR")


class DatabaseConnectionError(ApplicationBaseError):
    """Raised when database operations fail."""
    
    def __init__(self, message: str):
        super().__init__(message, "DATABASE_ERROR")


class ValidationError(ApplicationBaseError):
    """Raised when input validation fails."""
    
    def __init__(self, message: str):
        super().__init__(message, "VALIDATION_ERROR")