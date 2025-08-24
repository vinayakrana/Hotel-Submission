"""
Notification Tools for AI Agent
===============================

This module provides notification-related tools for the AI agent to send messages and alerts.
"""

import os
from datetime import datetime
from typing import List, Dict, Optional, Any
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class NotificationChannel(str, Enum):
    """Notification delivery channels"""
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"
    WHATSAPP = "whatsapp"
    IN_APP = "in_app"


class NotificationType(str, Enum):
    """Types of notifications"""
    BOOKING_CONFIRMATION = "booking_confirmation"
    CHECK_IN_REMINDER = "check_in_reminder"
    CHECK_OUT_REMINDER = "check_out_reminder"
    SERVICE_NOTIFICATION = "service_notification"
    MAINTENANCE_ALERT = "maintenance_alert"
    PROMOTIONAL = "promotional"
    EMERGENCY = "emergency"
    GENERAL = "general"


class NotificationTools:
    """Notification management tools for AI agent"""
    
    def __init__(self):
        self.notification_log = []
    
    def send_notification(
        self,
        recipient: str,
        message: str,
        notification_type: NotificationType = NotificationType.GENERAL,
        channel: NotificationChannel = NotificationChannel.IN_APP,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """Send a notification to a recipient"""
        try:
            notification = {
                'id': len(self.notification_log) + 1,
                'recipient': recipient,
                'message': message,
                'type': notification_type.value,
                'channel': channel.value,
                'metadata': metadata or {},
                'sent_at': datetime.utcnow().isoformat(),
                'status': 'sent'
            }
            
            self.notification_log.append(notification)
            logger.info(f"✅ Notification sent to {recipient} via {channel.value}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error sending notification: {e}")
            return False

    def get_notification_history(self, recipient: str = None) -> List[Dict[str, Any]]:
        """Get notification history for a recipient or all notifications"""
        try:
            if recipient:
                notifications = [n for n in self.notification_log if n['recipient'] == recipient]
            else:
                notifications = self.notification_log
            
            logger.info(f"✅ Retrieved {len(notifications)} notifications")
            return notifications
            
        except Exception as e:
            logger.error(f"❌ Error getting notification history: {e}")
            return []

    def create_booking_confirmation(self, guest_email: str, booking_details: Dict[str, Any]) -> bool:
        """Create and send booking confirmation notification"""
        try:
            message = f"Booking confirmed! Confirmation code: {booking_details.get('confirmation_code', 'N/A')}"
            
            return self.send_notification(
                recipient=guest_email,
                message=message,
                notification_type=NotificationType.BOOKING_CONFIRMATION,
                channel=NotificationChannel.EMAIL,
                metadata=booking_details
            )
            
        except Exception as e:
            logger.error(f"❌ Error creating booking confirmation: {e}")
            return False

    def send_service_notification(self, guest_id: int, service_message: str) -> bool:
        """Send service-related notification to guest"""
        try:
            return self.send_notification(
                recipient=f"guest_{guest_id}",
                message=service_message,
                notification_type=NotificationType.SERVICE_NOTIFICATION,
                channel=NotificationChannel.IN_APP
            )
            
        except Exception as e:
            logger.error(f"❌ Error sending service notification: {e}")
            return False

    def send_maintenance_alert(self, room_number: str, issue_description: str) -> bool:
        """Send maintenance alert to housekeeping"""
        try:
            message = f"Maintenance required in Room {room_number}: {issue_description}"
            
            return self.send_notification(
                recipient="housekeeping",
                message=message,
                notification_type=NotificationType.MAINTENANCE_ALERT,
                channel=NotificationChannel.IN_APP,
                metadata={'room_number': room_number, 'issue': issue_description}
            )
            
        except Exception as e:
            logger.error(f"❌ Error sending maintenance alert: {e}")
            return False


# Create global instance
notification_tools = NotificationTools()

# Export individual functions for direct use by agent
def send_notification(
    recipient: str,
    message: str,
    notification_type: NotificationType = NotificationType.GENERAL,
    channel: NotificationChannel = NotificationChannel.IN_APP
) -> bool:
    """Send a notification"""
    return notification_tools.send_notification(recipient, message, notification_type, channel)

def send_service_notification(guest_id: int, service_message: str) -> bool:
    """Send service notification to guest"""
    return notification_tools.send_service_notification(guest_id, service_message)

def send_maintenance_alert(room_number: str, issue_description: str) -> bool:
    """Send maintenance alert"""
    return notification_tools.send_maintenance_alert(room_number, issue_description)

def get_notification_history(recipient: str = None) -> List[Dict[str, Any]]:
    """Get notification history"""
    return notification_tools.get_notification_history(recipient)