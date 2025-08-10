"""
Timezone utilities for handling user timezone conversions
"""
from datetime import datetime, timedelta
from typing import Optional
import pytz
import logging

logger = logging.getLogger(__name__)


class TimezoneUtil:
    """Utility class for timezone conversions"""
    
    @staticmethod
    def convert_local_to_utc(local_datetime: datetime, timezone_str: str) -> datetime:
        """
        Convert a naive datetime from user's local timezone to UTC
        
        Args:
            local_datetime: Naive datetime object in user's local time
            timezone_str: Timezone string (e.g., 'America/New_York')
            
        Returns:
            datetime: UTC datetime object
        """
        try:
            # Get the user's timezone
            user_tz = pytz.timezone(timezone_str)
            
            # If the datetime is already timezone-aware, convert to UTC
            if local_datetime.tzinfo is not None:
                return local_datetime.astimezone(pytz.UTC).replace(tzinfo=None)
            
            # Localize the naive datetime to user's timezone
            localized_dt = user_tz.localize(local_datetime)
            
            # Convert to UTC and return as naive datetime
            utc_dt = localized_dt.astimezone(pytz.UTC)
            return utc_dt.replace(tzinfo=None)
            
        except pytz.exceptions.UnknownTimeZoneError:
            logger.warning(f"Unknown timezone: {timezone_str}, treating as UTC")
            return local_datetime
        except Exception as e:
            logger.error(f"Error converting timezone: {str(e)}")
            return local_datetime
    
    @staticmethod
    def convert_utc_to_local(utc_datetime: datetime, timezone_str: str) -> datetime:
        """
        Convert UTC datetime to user's local timezone
        
        Args:
            utc_datetime: UTC datetime object (naive)
            timezone_str: Target timezone string
            
        Returns:
            datetime: Local datetime object (naive)
        """
        try:
            # Get timezones
            utc_tz = pytz.UTC
            user_tz = pytz.timezone(timezone_str)
            
            # Make UTC datetime timezone-aware
            utc_aware = utc_tz.localize(utc_datetime)
            
            # Convert to user's timezone
            local_aware = utc_aware.astimezone(user_tz)
            
            # Return as naive datetime
            return local_aware.replace(tzinfo=None)
            
        except pytz.exceptions.UnknownTimeZoneError:
            logger.warning(f"Unknown timezone: {timezone_str}, returning UTC")
            return utc_datetime
        except Exception as e:
            logger.error(f"Error converting from UTC: {str(e)}")
            return utc_datetime
    
    @staticmethod
    def calculate_reminder_time(deadline_utc: datetime, user_timezone: str, days_before: int) -> datetime:
        """
        Calculate when to send a reminder in UTC, considering user's timezone
        
        Args:
            deadline_utc: Application deadline in UTC
            user_timezone: User's timezone
            days_before: Days before deadline to send reminder
            
        Returns:
            datetime: UTC datetime when reminder should be sent
        """
        try:
            # Convert deadline to user's local time
            local_deadline = TimezoneUtil.convert_utc_to_local(deadline_utc, user_timezone)
            
            # Calculate reminder time in local timezone (e.g., 9 AM local time)
            reminder_date = local_deadline.date()
            reminder_date = reminder_date - timedelta(days=days_before)
            reminder_time = datetime.combine(reminder_date, datetime.strptime("09:00", "%H:%M").time())
            
            # Convert back to UTC
            reminder_utc = TimezoneUtil.convert_local_to_utc(reminder_time, user_timezone)
            
            return reminder_utc
            
        except Exception as e:
            logger.error(f"Error calculating reminder time: {str(e)}")
            # Fallback: simple UTC calculation
            return deadline_utc - timedelta(days=days_before)
    
    @staticmethod
    def is_business_hours(utc_datetime: datetime, timezone_str: str) -> bool:
        """
        Check if the given UTC time falls within business hours (9 AM - 6 PM) in the user's timezone
        
        Args:
            utc_datetime: UTC datetime to check
            timezone_str: User's timezone
            
        Returns:
            bool: True if within business hours
        """
        try:
            local_time = TimezoneUtil.convert_utc_to_local(utc_datetime, timezone_str)
            hour = local_time.hour
            
            # Business hours: 9 AM to 6 PM
            return 9 <= hour < 18
            
        except Exception as e:
            logger.error(f"Error checking business hours: {str(e)}")
            # Default to True if we can't determine
            return True


# Helper functions for backward compatibility
def convert_local_to_utc(local_datetime: datetime, timezone_str: str) -> datetime:
    return TimezoneUtil.convert_local_to_utc(local_datetime, timezone_str)


def convert_utc_to_local(utc_datetime: datetime, timezone_str: str) -> datetime:
    return TimezoneUtil.convert_utc_to_local(utc_datetime, timezone_str)


def calculate_reminder_time(deadline_utc: datetime, user_timezone: str, days_before: int) -> datetime:
    return TimezoneUtil.calculate_reminder_time(deadline_utc, user_timezone, days_before)