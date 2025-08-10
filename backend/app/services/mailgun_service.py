"""
Mailgun Email Service - Implementation of IEmailService
Follows Interface Segregation Principle and Single Responsibility Principle
"""
import requests
import os
import logging
from typing import Dict, Any, Optional
import asyncio
from concurrent.futures import ThreadPoolExecutor

from app.core.interfaces import IEmailService, EmailTemplate
from app.core.exceptions import CoverLetterGenerationError

logger = logging.getLogger(__name__)


class MailgunEmailService(IEmailService):
    """
    Mailgun email service implementation.
    Handles all email operations using Mailgun API.
    """
    
    def __init__(self):
        self._api_key = os.getenv("MAILGUN_API_KEY")
        self._domain = os.getenv("MAILGUN_DOMAIN", "your-domain.mailgun.org")
        self._from_email = os.getenv("MAILGUN_FROM_EMAIL", "noreply@your-domain.com")
        self._base_url = f"https://api.mailgun.net/v3/{self._domain}"
        
        if not self._api_key:
            raise ValueError("MAILGUN_API_KEY environment variable is required")
        
        if "***REMOVED***" in self._api_key:
            logger.info("Mailgun service initialized with provided API key")
        
        self._executor = ThreadPoolExecutor(max_workers=3)
        self._session = requests.Session()
        self._session.auth = ("api", self._api_key)
        
        # Email templates
        self._templates = self._initialize_templates()
        
        logger.info(f"MailgunEmailService initialized for domain: {self._domain}")
    
    def _initialize_templates(self) -> Dict[EmailTemplate, Dict[str, str]]:
        """Initialize email templates"""
        return {
            EmailTemplate.DEADLINE_REMINDER: {
                "subject": " Application Deadline Reminder - {company} ({role})",
                "template": """
Dear Job Seeker,

This is a friendly reminder about your upcoming application deadline:

 Company: {company}
 Position: {role}
 Deadline: {deadline}
 Days Remaining: {days_remaining}

{reminder_message}

Application Details:
 Applied on: {applied_date}
 Current Status: {current_status}

Next Steps:
{next_steps}

Best regards,
Job Application Tracker

---
This is an automated reminder from your Job Application Tracker.
You can manage your preferences or view your applications at any time.
                """
            },
            EmailTemplate.GRACE_PERIOD_NOTIFICATION: {
                "subject": " Grace Period Started - {company} ({role})",
                "template": """
Dear Job Seeker,

Your application deadline has passed, but don't worry! We've started a grace period:

 Company: {company}
 Position: {role}
 Original Deadline: {deadline}
 Grace Period Until: {grace_period_end}

What this means:
 You still have {grace_period_days} days to hear back
 Your application remains active during this time
 We'll notify you before any automatic archiving

Current Status: {current_status}

If you've heard back from the company, please update your application status to keep your records accurate.

Best regards,
Job Application Tracker
                """
            },
            EmailTemplate.AUTO_ARCHIVE_WARNING: {
                "subject": " Auto-Archive Warning - {company} ({role})",
                "template": """
Dear Job Seeker,

Your application will be automatically archived soon:

 Company: {company}
 Position: {role}
 Will be archived on: {archive_date}
 Days until archiving: {days_until_archive}

This application has been inactive for an extended period. If you:
 Have heard back from the company, please update the status
 Are still waiting for a response, you can extend the tracking period
 Want to keep this application active, please update it

Current Status: {current_status}
Applied on: {applied_date}

To prevent archiving, simply update your application status or extend the deadline.

Best regards,
Job Application Tracker
                """
            },
            EmailTemplate.FOLLOW_UP_REMINDER: {
                "subject": " Follow-up Suggestion - {company} ({role})",
                "template": """
Dear Job Seeker,

It might be a good time to follow up on your application:

 Company: {company}
 Position: {role}
 Applied on: {applied_date}
 Days since application: {days_since_application}

Suggested follow-up actions:
 Send a polite follow-up email to the hiring manager
 Connect with employees on LinkedIn
 Check the company's career page for updates

Tips for following up:
 Be professional and concise
 Reiterate your interest in the position
 Mention any new relevant experiences or skills

Current Status: {current_status}

Good luck with your follow-up!

Best regards,
Job Application Tracker
                """
            }
        }
    
    async def send_reminder_email(
        self, 
        to_email: str,
        subject: str,
        template_name: EmailTemplate,
        template_data: Dict[str, Any]
    ) -> bool:
        """Send a reminder email using a template"""
        try:
            logger.info(f"Sending {template_name.value} email to {to_email}")
            
            if template_name not in self._templates:
                logger.error(f"Unknown template: {template_name}")
                return False
            
            template_config = self._templates[template_name]
            
            # Format subject and content
            formatted_subject = template_config["subject"].format(**template_data)
            formatted_content = template_config["template"].format(**template_data)
            
            # Send email
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self._executor,
                self._send_email_sync,
                to_email,
                formatted_subject,
                formatted_content,
                "text/plain"
            )
            
            if result:
                logger.info(f"Successfully sent {template_name.value} email to {to_email}")
                return True
            else:
                logger.error(f"Failed to send {template_name.value} email to {to_email}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending reminder email: {str(e)}")
            return False
    
    async def send_plain_email(
        self,
        to_email: str,
        subject: str,
        content: str,
        content_type: str = "text/plain"
    ) -> bool:
        """Send a plain email"""
        try:
            logger.info(f"Sending plain email to {to_email}")
            
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self._executor,
                self._send_email_sync,
                to_email,
                subject,
                content,
                content_type
            )
            
            if result:
                logger.info(f"Successfully sent plain email to {to_email}")
                return True
            else:
                logger.error(f"Failed to send plain email to {to_email}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending plain email: {str(e)}")
            return False
    
    def _send_email_sync(
        self,
        to_email: str,
        subject: str,
        content: str,
        content_type: str
    ) -> Optional[str]:
        """Synchronous email sending for threading"""
        try:
            data = {
                "from": self._from_email,
                "to": to_email,
                "subject": subject,
            }
            
            if content_type == "text/html":
                data["html"] = content
            else:
                data["text"] = content
            
            response = self._session.post(
                f"{self._base_url}/messages",
                data=data,
                timeout=30
            )
            
            if response.status_code == 200:
                response_data = response.json()
                message_id = response_data.get("id")
                logger.info(f"Email sent successfully. Message ID: {message_id}")
                return message_id
            else:
                logger.error(f"Mailgun API error: {response.status_code} - {response.text}")
                return None
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {str(e)}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return None
    
    async def verify_email_delivery(self, message_id: str) -> Dict[str, Any]:
        """Verify if email was delivered successfully"""
        try:
            logger.info(f"Verifying email delivery for message ID: {message_id}")
            
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self._executor,
                self._verify_delivery_sync,
                message_id
            )
            
            return result if result else {"status": "unknown", "error": "Failed to verify delivery"}
            
        except Exception as e:
            logger.error(f"Error verifying email delivery: {str(e)}")
            return {"status": "error", "error": str(e)}
    
    def _verify_delivery_sync(self, message_id: str) -> Optional[Dict[str, Any]]:
        """Synchronous delivery verification for threading"""
        try:
            # Extract the actual message ID from the full message ID
            if "<" in message_id and ">" in message_id:
                clean_message_id = message_id.strip("<>").split("@")[0]
            else:
                clean_message_id = message_id
            
            response = self._session.get(
                f"{self._base_url}/events",
                params={
                    "message-id": clean_message_id,
                    "event": "delivered"
                },
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                events = data.get("items", [])
                
                if events:
                    latest_event = events[0]  # Most recent event
                    return {
                        "status": "delivered",
                        "timestamp": latest_event.get("timestamp"),
                        "recipient": latest_event.get("recipient"),
                        "event": latest_event.get("event")
                    }
                else:
                    return {"status": "pending", "message": "No delivery events found yet"}
            else:
                logger.warning(f"Could not verify delivery: {response.status_code}")
                return {"status": "unknown", "error": f"API returned {response.status_code}"}
                
        except Exception as e:
            logger.error(f"Delivery verification failed: {str(e)}")
            return {"status": "error", "error": str(e)}
    
    def get_template_preview(self, template_name: EmailTemplate, template_data: Dict[str, Any]) -> Dict[str, str]:
        """Get a preview of the email template"""
        if template_name not in self._templates:
            return {"error": f"Unknown template: {template_name}"}
        
        template_config = self._templates[template_name]
        
        try:
            formatted_subject = template_config["subject"].format(**template_data)
            formatted_content = template_config["template"].format(**template_data)
            
            return {
                "subject": formatted_subject,
                "content": formatted_content,
                "template": template_name.value
            }
        except KeyError as e:
            return {"error": f"Missing template data: {str(e)}"}
    
    async def close(self) -> None:
        """Close the email service connections"""
        if self._session:
            self._session.close()
        
        if self._executor:
            self._executor.shutdown(wait=True)
        
        logger.info("MailgunEmailService connections closed")