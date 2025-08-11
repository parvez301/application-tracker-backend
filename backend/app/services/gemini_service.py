"""
Gemini AI Service - Implementation of ICoverLetterService
Follows Interface Segregation Principle and Single Responsibility Principle
"""

import asyncio
import logging
import os
from concurrent.futures import ThreadPoolExecutor
from typing import Optional

import google.generativeai as genai
from app.core.exceptions import CoverLetterGenerationError
from app.core.interfaces import ICoverLetterService

logger = logging.getLogger(__name__)


class GeminiService(ICoverLetterService):
    """
    Gemini AI service for generating cover letters and follow-up emails.
    Implements ICoverLetterService interface.
    """

    def __init__(self):
        self._api_key = os.getenv("GEMINI_API_KEY")
        if not self._api_key:
            raise CoverLetterGenerationError(
                "GEMINI_API_KEY environment variable is required"
            )

        self._configure_client()
        self._executor = ThreadPoolExecutor(max_workers=3)
        logger.info("GeminiService initialized successfully")

    def _configure_client(self):
        """Configure the Gemini client with fallback models."""
        genai.configure(api_key=self._api_key)

        # Try different model configurations
        model_options = [
            "gemini-1.5-flash",
            "gemini-1.0-pro",
            "models/gemini-1.5-flash",
        ]

        for model_name in model_options:
            try:
                self._model = genai.GenerativeModel(model_name)
                logger.info(f"Using Gemini model: {model_name}")
                break
            except Exception as e:
                logger.warning(f"Failed to initialize model {model_name}: {str(e)}")
                continue
        else:
            raise CoverLetterGenerationError("Failed to initialize any Gemini model")

    def _generate_cover_letter_sync(
        self, company: str, role: str, job_description: str, resume_content: str
    ) -> str:
        """Synchronous cover letter generation for threading"""
        prompt = f"""
Generate a professional cover letter for the following job application:

Company: {company}
Role: {role}
Job Description: {job_description}

Resume/Background: {resume_content}

Instructions:
- Write a compelling cover letter that highlights relevant experience
- Match skills from the resume to the job requirements
- Keep it concise and professional (3-4 paragraphs)
- Include specific examples when possible
- End with a strong call to action
- Format as plain text

Cover Letter:
"""

        try:
            response = self._model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Sync cover letter generation failed: {str(e)}")
            raise CoverLetterGenerationError(f"AI generation failed: {str(e)}")

    async def generate_cover_letter(
        self, company: str, role: str, job_description: str, resume_content: str
    ) -> str:
        """
        Generate a cover letter using Gemini AI.

        Args:
            company: Company name
            role: Job role/position
            job_description: Full job description
            resume_content: User's resume content

        Returns:
            Generated cover letter text

        Raises:
            CoverLetterGenerationError: If generation fails
        """
        try:
            logger.info(f"Generating cover letter for {company} - {role}")

            loop = asyncio.get_event_loop()
            cover_letter = await loop.run_in_executor(
                self._executor,
                self._generate_cover_letter_sync,
                company,
                role,
                job_description,
                resume_content,
            )

            logger.info(f"Successfully generated cover letter for {company}")
            return cover_letter

        except Exception as e:
            logger.error(f"Failed to generate cover letter: {str(e)}")
            raise CoverLetterGenerationError(
                f"Failed to generate cover letter: {str(e)}"
            )

    async def regenerate_cover_letter(
        self, company: str, role: str, job_description: str, resume_content: str
    ) -> str:
        """
        Regenerate a cover letter (same as generate for this implementation).

        Args:
            company: Company name
            role: Job role/position
            job_description: Full job description
            resume_content: User's resume content

        Returns:
            Regenerated cover letter text
        """
        return await self.generate_cover_letter(
            company, role, job_description, resume_content
        )

    async def generate_follow_up_email(
        self, company: str, role: str, days_since_application: int
    ) -> str:
        """Generate a follow-up email template"""
        prompt = f"""
Generate a professional follow-up email for a job application:

Company: {company}
Role: {role}
Days since application: {days_since_application}

Instructions:
- Write a polite follow-up email
- Express continued interest in the role
- Ask about the status of the application
- Keep it brief and professional
- Format as plain text

Follow-up Email:
"""

        loop = asyncio.get_event_loop()
        try:
            email = await loop.run_in_executor(
                self.executor, lambda: self.model.generate_content(prompt).text.strip()
            )
            return email
        except Exception as e:
            return f"Error generating follow-up email: {str(e)}"


gemini_service = GeminiService()
