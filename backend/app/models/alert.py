"""
Alert model - Supabase schema aligned
"""
from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum
import uuid


class AlertClass(str, Enum):
    """Alert classification types"""
    SENTIMENT_ALERT = "sentiment_alert"
    WELLNESS_ALERT = "wellness_alert"


class AlertPriority(str, Enum):
    """Alert priority levels"""
    HIGH = "High"
    MID = "Mid"
    LOW = "Low"


class AlertStatus(str, Enum):
    """Alert status states"""
    OPEN = "open"
    CLOSED = "closed"
    UNDER_REVIEW = "under_review"


class Alert(BaseModel):
    """Alert model for monitoring guest sentiment and wellness"""
    
    id: str
    alert_class: str  # sentiment_alert, wellness_alert
    alert_priority: str  # High, Mid, Low
    status: str  # open, closed, under_review
    
    # Guest and context information
    guest_id: str
    guest_name: Optional[str] = None
    room_number: Optional[str] = None
    
    # Alert details
    title: str
    message: str
    context: Optional[Dict[str, Any]] = None
    
    # Action and resolution
    recommended_action: Optional[str] = None
    requires_immediate_attention: bool = False
    
    # Staff response tracking
    acknowledged_by: Optional[str] = None
    acknowledged_at: Optional[datetime] = None
    resolved_by: Optional[str] = None
    resolved_at: Optional[datetime] = None
    resolution_notes: Optional[str] = None
    
    # Timestamps
    created_at: datetime
    updated_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
        
    @classmethod
    def create_new(
        cls,
        alert_class: str,
        alert_priority: str,
        guest_id: str,
        guest_name: str,
        title: str,
        message: str,
        room_number: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        recommended_action: Optional[str] = None,
        requires_immediate_attention: bool = False,
        status: str = "open"
    ):
        """Create a new alert instance for database insertion"""
        return {
            'id': str(uuid.uuid4()),
            'alert_class': alert_class,
            'alert_priority': alert_priority,
            'status': status,
            'guest_id': guest_id,
            'guest_name': guest_name,
            'room_number': room_number,
            'title': title,
            'message': message,
            'context': context,
            'recommended_action': recommended_action,
            'requires_immediate_attention': requires_immediate_attention,
            'acknowledged_by': None,
            'acknowledged_at': None,
            'resolved_by': None,
            'resolved_at': None,
            'resolution_notes': None,
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat()
        }