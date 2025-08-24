"""
Admin management endpoints - Updated with maintenance dashboard and alerts system
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from supabase import create_client
import os
import logging

from app.api.v1.auth import get_current_admin
from app.models.alert import Alert, AlertClass, AlertPriority, AlertStatus

# Initialize Supabase
supabase_url = os.getenv('SUPABASE_URL')
supabase_key = os.getenv('SUPABASE_KEY')
supabase = create_client(supabase_url, supabase_key) if supabase_url and supabase_key else None

logger = logging.getLogger(__name__)
router = APIRouter()


# Response Models
class RoomMaintenanceStatus(BaseModel):
    room_id: str
    room_number: str
    status: str  # 'Available', 'Occupied', 'Maintenance', 'Out of Order'
    urgency: str  # 'Green', 'Amber', 'Red'
    last_cleaned: Optional[datetime] = None
    maintenance_notes: Optional[str] = None
    guest_name: Optional[str] = None

class AlertSummary(BaseModel):
    id: str
    alert_class: str
    alert_priority: str
    status: str
    guest_name: str
    room_number: Optional[str]
    title: str
    message: str
    requires_immediate_attention: bool
    created_at: datetime

class MaintenanceDashboard(BaseModel):
    rooms_status: List[RoomMaintenanceStatus]
    active_alerts: List[AlertSummary]
    summary: Dict[str, Any]

@router.get("/dashboard", response_model=MaintenanceDashboard)
async def get_maintenance_dashboard(
    current_admin: Dict[str, Any] = Depends(get_current_admin)
):
    """Get maintenance dashboard with room status and active alerts"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        # Get all rooms with current status
        rooms_response = supabase.table('rooms').select('*').execute()
        rooms_data = rooms_response.data if rooms_response.data else []
        
        # Get current bookings to check occupancy
        current_time = datetime.now()
        bookings_response = supabase.table('bookings').select('*, guests(full_name)').gte('check_out', current_time.isoformat()).lte('check_in', current_time.isoformat()).execute()
        current_bookings = {b['room_id']: b for b in (bookings_response.data or [])}
        
        # Process room status with urgency indicators
        rooms_status = []
        for room in rooms_data:
            urgency = "Green"  # Default
            guest_name = None
            
            # Check if room is currently occupied
            if room['id'] in current_bookings:
                guest_name = current_bookings[room['id']]['guests']['full_name']
                if room['status'] == 'Maintenance':
                    urgency = "Red"  # Occupied room needing maintenance
                elif room['status'] == 'Occupied':
                    urgency = "Green"
            else:
                # Unoccupied rooms
                if room['status'] == 'Out of Order':
                    urgency = "Red"
                elif room['status'] == 'Maintenance':
                    urgency = "Amber"
                elif room['status'] == 'Available':
                    urgency = "Green"
            
            rooms_status.append(RoomMaintenanceStatus(
                room_id=room['id'],
                room_number=room['room_number'],
                status=room['status'],
                urgency=urgency,
                guest_name=guest_name
            ))
        
        # Get active alerts
        alerts_response = supabase.table('alerts').select('*, guests(full_name)').neq('status', 'closed').order('created_at', desc=True).limit(20).execute()
        alerts_data = alerts_response.data if alerts_response.data else []
        
        active_alerts = []
        for alert in alerts_data:
            active_alerts.append(AlertSummary(
                id=alert['id'],
                alert_class=alert['alert_class'],
                alert_priority=alert['alert_priority'],
                status=alert['status'],
                guest_name=alert['guests']['full_name'] if alert.get('guests') else alert.get('guest_name', 'Unknown'),
                room_number=alert.get('room_number'),
                title=alert['title'],
                message=alert['message'],
                requires_immediate_attention=alert['requires_immediate_attention'],
                created_at=datetime.fromisoformat(alert['created_at'])
            ))
        
        # Generate summary statistics
        room_counts = {
            'total': len(rooms_status),
            'available': len([r for r in rooms_status if r.status == 'Available']),
            'occupied': len([r for r in rooms_status if r.status == 'Occupied']),
            'maintenance': len([r for r in rooms_status if r.status == 'Maintenance']),
            'out_of_order': len([r for r in rooms_status if r.status == 'Out of Order'])
        }
        
        urgency_counts = {
            'red': len([r for r in rooms_status if r.urgency == 'Red']),
            'amber': len([r for r in rooms_status if r.urgency == 'Amber']), 
            'green': len([r for r in rooms_status if r.urgency == 'Green'])
        }
        
        alert_counts = {
            'total': len(active_alerts),
            'high_priority': len([a for a in active_alerts if a.alert_priority == 'High']),
            'immediate_attention': len([a for a in active_alerts if a.requires_immediate_attention]),
            'sentiment_alerts': len([a for a in active_alerts if a.alert_class == 'sentiment_alert']),
            'wellness_alerts': len([a for a in active_alerts if a.alert_class == 'wellness_alert'])
        }
        
        logger.info(f"✅ Maintenance dashboard loaded for admin {current_admin['email']}")
        
        return MaintenanceDashboard(
            rooms_status=rooms_status,
            active_alerts=active_alerts,
            summary={
                "rooms": room_counts,
                "urgency": urgency_counts,
                "alerts": alert_counts,
                "last_updated": datetime.now().isoformat()
            }
        )
        
    except Exception as e:
        logger.error(f"❌ Error loading maintenance dashboard: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to load maintenance dashboard"
        )


# Alert Management Endpoints
@router.get("/alerts", response_model=List[AlertSummary])
async def get_all_alerts(
    current_admin: Dict[str, Any] = Depends(get_current_admin),
    status: Optional[str] = Query(None, description="Filter by status: open, closed, under_review"),
    alert_class: Optional[str] = Query(None, description="Filter by class: sentiment_alert, wellness_alert"),
    priority: Optional[str] = Query(None, description="Filter by priority: High, Mid, Low"),
    limit: int = Query(50, description="Number of alerts to return")
):
    """Get all alerts with optional filtering"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        query = supabase.table('alerts').select('*, guests(full_name)')
        
        # Apply filters
        if status:
            query = query.eq('status', status)
        if alert_class:
            query = query.eq('alert_class', alert_class)
        if priority:
            query = query.eq('alert_priority', priority)
        
        # Execute query with ordering and limit
        response = query.order('created_at', desc=True).limit(limit).execute()
        alerts_data = response.data if response.data else []
        
        alerts = []
        for alert in alerts_data:
            alerts.append(AlertSummary(
                id=alert['id'],
                alert_class=alert['alert_class'],
                alert_priority=alert['alert_priority'],
                status=alert['status'],
                guest_name=alert['guests']['full_name'] if alert.get('guests') else alert.get('guest_name', 'Unknown'),
                room_number=alert.get('room_number'),
                title=alert['title'],
                message=alert['message'],
                requires_immediate_attention=alert['requires_immediate_attention'],
                created_at=datetime.fromisoformat(alert['created_at'])
            ))
        
        logger.info(f"✅ Retrieved {len(alerts)} alerts for admin {current_admin['email']}")
        return alerts
        
    except Exception as e:
        logger.error(f"❌ Error retrieving alerts: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve alerts")

@router.post("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(
    alert_id: str,
    current_admin: Dict[str, Any] = Depends(get_current_admin)
):
    """Acknowledge an alert"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        # Update alert status
        update_data = {
            'status': 'under_review',
            'acknowledged_by': current_admin['id'],
            'acknowledged_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        
        response = supabase.table('alerts').update(update_data).eq('id', alert_id).execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        logger.info(f"✅ Alert {alert_id} acknowledged by admin {current_admin['email']}")
        
        return {
            "status": "acknowledged",
            "alert_id": alert_id,
            "acknowledged_by": current_admin['email'],
            "acknowledged_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error acknowledging alert {alert_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to acknowledge alert")

@router.post("/alerts/{alert_id}/resolve")
async def resolve_alert(
    alert_id: str,
    resolution_notes: str,
    current_admin: Dict[str, Any] = Depends(get_current_admin)
):
    """Resolve an alert with notes"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        # Update alert status
        update_data = {
            'status': 'closed',
            'resolved_by': current_admin['id'],
            'resolved_at': datetime.now().isoformat(),
            'resolution_notes': resolution_notes,
            'updated_at': datetime.now().isoformat()
        }
        
        response = supabase.table('alerts').update(update_data).eq('id', alert_id).execute()
        
        if not response.data:
            raise HTTPException(status_code=404, detail="Alert not found")
        
        logger.info(f"✅ Alert {alert_id} resolved by admin {current_admin['email']}")
        
        return {
            "status": "resolved",
            "alert_id": alert_id,
            "resolved_by": current_admin['email'],
            "resolved_at": datetime.now().isoformat(),
            "resolution_notes": resolution_notes
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error resolving alert {alert_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to resolve alert")

@router.get("/guests")
async def get_all_guests(
    current_admin: Dict[str, Any] = Depends(get_current_admin),
    skip: int = 0,
    limit: int = 100
):
    """Get all guests (admin only)"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        response = supabase.table('guests').select('*').range(skip, skip + limit - 1).execute()
        guests_data = response.data if response.data else []
        
        logger.info(f"✅ Retrieved {len(guests_data)} guests for admin {current_admin['email']}")
        
        return {
            "total": len(guests_data),
            "guests": guests_data,
            "skip": skip,
            "limit": limit
        }
        
    except Exception as e:
        logger.error(f"❌ Error retrieving guests: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve guests")


@router.get("/rooms/status")
async def get_rooms_status(
    current_admin: Dict[str, Any] = Depends(get_current_admin),
    urgency_filter: Optional[str] = Query(None, description="Filter by urgency: Red, Amber, Green")
):
    """Get detailed room status information"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        # Get all rooms with current status
        rooms_response = supabase.table('rooms').select('*').execute()
        rooms_data = rooms_response.data if rooms_data else []
        
        # Get current bookings to check occupancy
        current_time = datetime.now()
        bookings_response = supabase.table('bookings').select('*, guests(full_name)').gte('check_out', current_time.isoformat()).lte('check_in', current_time.isoformat()).execute()
        current_bookings = {b['room_id']: b for b in (bookings_response.data or [])}
        
        # Process room status with urgency indicators
        rooms_status = []
        for room in rooms_data:
            urgency = "Green"
            guest_name = None
            
            # Check if room is currently occupied
            if room['id'] in current_bookings:
                guest_name = current_bookings[room['id']]['guests']['full_name']
                if room['status'] == 'Maintenance':
                    urgency = "Red"
                elif room['status'] == 'Occupied':
                    urgency = "Green"
            else:
                if room['status'] == 'Out of Order':
                    urgency = "Red"
                elif room['status'] == 'Maintenance':
                    urgency = "Amber"
                elif room['status'] == 'Available':
                    urgency = "Green"
            
            room_status = RoomMaintenanceStatus(
                room_id=room['id'],
                room_number=room['room_number'],
                status=room['status'],
                urgency=urgency,
                guest_name=guest_name
            )
            
            # Apply urgency filter if specified
            if not urgency_filter or room_status.urgency == urgency_filter:
                rooms_status.append(room_status)
        
        logger.info(f"✅ Retrieved status for {len(rooms_status)} rooms for admin {current_admin['email']}")
        
        return {
            "rooms": rooms_status,
            "summary": {
                "total": len(rooms_status),
                "red_urgency": len([r for r in rooms_status if r.urgency == "Red"]),
                "amber_urgency": len([r for r in rooms_status if r.urgency == "Amber"]),
                "green_urgency": len([r for r in rooms_status if r.urgency == "Green"])
            }
        }
        
    except Exception as e:
        logger.error(f"❌ Error retrieving room status: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve room status")

@router.get("/operations")
async def get_live_operations(
    current_admin: Dict[str, Any] = Depends(get_current_admin)
):
    """Get live operations data"""
    try:
        if not supabase:
            raise HTTPException(status_code=500, detail="Database connection not available")
        
        # Get recent bookings
        today = datetime.now().date()
        bookings_response = supabase.table('bookings').select('*, guests(full_name), rooms(room_number)').gte('check_in', today.isoformat()).limit(10).execute()
        active_bookings = bookings_response.data if bookings_response.data else []
        
        # Get pending alerts
        alerts_response = supabase.table('alerts').select('*').eq('status', 'open').eq('requires_immediate_attention', True).limit(5).execute()
        urgent_alerts = alerts_response.data if alerts_response.data else []
        
        logger.info(f"✅ Retrieved live operations data for admin {current_admin['email']}")
        
        return {
            "active_bookings": active_bookings,
            "urgent_alerts": urgent_alerts,
            "summary": {
                "total_bookings_today": len(active_bookings),
                "urgent_alerts_count": len(urgent_alerts),
                "last_updated": datetime.now().isoformat()
            }
        }
        
    except Exception as e:
        logger.error(f"❌ Error retrieving operations data: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve live operations data")