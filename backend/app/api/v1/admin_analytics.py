"""
Admin Analytics API endpoints
Handles sentiment analysis dashboard, wellness alerts, and guest analytics
"""

from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import random
import logging

from app.core.database import get_db
from app.models.guest import Guest
from app.auth.dependencies import get_current_admin

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/admin/analytics", tags=["admin-analytics"])


# Pydantic models for API responses
from pydantic import BaseModel, Field

class SentimentHistogram(BaseModel):
    sentiment_class: str  # positive, negative, neutral
    count: int
    percentage: float

class SentimentTrend(BaseModel):
    timestamp: datetime
    avg_sentiment_score: float
    message_count: int

class GuestSentimentDetail(BaseModel):
    guest_id: str
    guest_name: str
    room_number: Optional[str]
    current_sentiment: str
    avg_sentiment_score: float
    total_messages: int
    last_message_time: datetime
    sentiment_reasoning: str
    topic_summary: str

class WellnessAlert(BaseModel):
    alert_id: str
    guest_id: str
    guest_name: str
    room_number: Optional[str]
    alert_level: str  # LOW, MEDIUM, HIGH, CRITICAL
    message: str
    recommended_action: str
    requires_immediate_attention: bool
    timestamp: datetime
    status: str  # pending, acknowledged, resolved

class TopicSummary(BaseModel):
    topic: str
    sentiment_impact: str  # positive, negative, neutral
    frequency: int
    impact_score: float  # -1.0 to 1.0
    sample_messages: List[str]

class AnalyticsSummary(BaseModel):
    total_guests: int
    active_conversations: int
    avg_sentiment_score: float
    wellness_alerts_today: int
    critical_alerts: int
    resolution_rate: float


# Dashboard Overview
@router.get("/dashboard", response_model=Dict[str, Any])
async def get_analytics_dashboard(
    date_range: int = Query(7, description="Days to look back"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get comprehensive analytics dashboard data
    Returns sentiment analysis, wellness alerts, and key metrics
    """
    try:
        # Generate sample data for demo
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=date_range)
        
        return {
            "summary": {
                "total_guests": 45,
                "active_conversations": 12,
                "avg_sentiment_score": 0.65,
                "wellness_alerts_today": 3,
                "critical_alerts": 1,
                "resolution_rate": 0.92
            },
            "sentiment_histogram": [
                {"sentiment_class": "positive", "count": 28, "percentage": 62.2},
                {"sentiment_class": "neutral", "count": 12, "percentage": 26.7},
                {"sentiment_class": "negative", "count": 5, "percentage": 11.1}
            ],
            "wellness_alerts_summary": {
                "total_alerts": 15,
                "by_severity": {
                    "critical": 1,
                    "high": 3,
                    "medium": 7,
                    "low": 4
                }
            },
            "date_range": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "days": date_range
            }
        }
        
    except Exception as e:
        logger.error(f"Dashboard data retrieval failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve dashboard data")


# Sentiment Analysis Endpoints
@router.get("/sentiment/histogram", response_model=List[SentimentHistogram])
async def get_sentiment_histogram(
    hours: int = Query(24, description="Hours to look back"),
    db: AsyncSession = Depends(get_db)
):
    """Get sentiment distribution histogram"""
    # Sample data
    return [
        SentimentHistogram(sentiment_class="positive", count=28, percentage=62.2),
        SentimentHistogram(sentiment_class="neutral", count=12, percentage=26.7),
        SentimentHistogram(sentiment_class="negative", count=5, percentage=11.1)
    ]


@router.get("/sentiment/trends", response_model=List[SentimentTrend])
async def get_sentiment_trends(
    hours: int = Query(24, description="Hours to look back"),
    interval: str = Query("1h", description="Time interval (1h, 4h, 1d)"),
    db: AsyncSession = Depends(get_db)
):
    """Get temporal sentiment score trends"""
    # Generate sample trend data
    trends = []
    current_time = datetime.utcnow()
    
    for i in range(hours):
        timestamp = current_time - timedelta(hours=i)
        # Simulate varying sentiment scores
        base_score = 0.6
        variation = (random.random() - 0.5) * 0.4  # ±0.2 variation
        avg_score = max(-1.0, min(1.0, base_score + variation))
        
        trends.append(SentimentTrend(
            timestamp=timestamp,
            avg_sentiment_score=round(avg_score, 2),
            message_count=random.randint(5, 25)
        ))
    
    return list(reversed(trends))  # Return chronologically


@router.get("/sentiment/guests", response_model=List[GuestSentimentDetail])
async def get_guest_sentiment_details(
    sentiment_filter: Optional[str] = Query(None, description="Filter by sentiment: positive, negative, neutral"),
    sort_by: str = Query("last_message_time", description="Sort by: sentiment_score, last_message_time"),
    limit: int = Query(20, description="Number of results"),
    db: AsyncSession = Depends(get_db)
):
    """Get detailed sentiment analysis for individual guests"""
    # Sample guest sentiment data
    sample_guests = [
        GuestSentimentDetail(
            guest_id="guest_001",
            guest_name="Priya Sharma", 
            room_number="504",
            current_sentiment="positive",
            avg_sentiment_score=0.8,
            total_messages=12,
            last_message_time=datetime.utcnow() - timedelta(minutes=15),
            sentiment_reasoning="Guest expressed satisfaction with room service and amenities",
            topic_summary="Room service quality, amenities satisfaction"
        ),
        GuestSentimentDetail(
            guest_id="guest_002",
            guest_name="Rajesh Kumar",
            room_number="302", 
            current_sentiment="negative",
            avg_sentiment_score=-0.4,
            total_messages=8,
            last_message_time=datetime.utcnow() - timedelta(hours=2),
            sentiment_reasoning="Guest complained about noise and slow WiFi",
            topic_summary="Noise complaints, connectivity issues"
        ),
        GuestSentimentDetail(
            guest_id="guest_003",
            guest_name="Anita Desai",
            room_number="201",
            current_sentiment="neutral",
            avg_sentiment_score=0.1,
            total_messages=6,
            last_message_time=datetime.utcnow() - timedelta(hours=1),
            sentiment_reasoning="Guest making standard service inquiries",
            topic_summary="General inquiries, checkout process"
        )
    ]
    
    # Filter by sentiment if specified
    if sentiment_filter:
        sample_guests = [g for g in sample_guests if g.current_sentiment == sentiment_filter]
    
    return sample_guests[:limit]


@router.get("/sentiment/topics", response_model=List[TopicSummary])
async def get_sentiment_topic_analysis(
    hours: int = Query(24, description="Hours to look back"),
    db: AsyncSession = Depends(get_db)
):
    """Get topic analysis showing what's driving sentiment changes"""
    return [
        TopicSummary(
            topic="Room Service",
            sentiment_impact="positive",
            frequency=15,
            impact_score=0.7,
            sample_messages=[
                "The food was amazing!",
                "Quick delivery and great taste",
                "Room service exceeded expectations"
            ]
        ),
        TopicSummary(
            topic="WiFi Issues", 
            sentiment_impact="negative",
            frequency=8,
            impact_score=-0.6,
            sample_messages=[
                "WiFi is very slow",
                "Cannot connect to internet",
                "Connection keeps dropping"
            ]
        ),
        TopicSummary(
            topic="Check-in Process",
            sentiment_impact="neutral",
            frequency=12,
            impact_score=0.2,
            sample_messages=[
                "How do I check in?",
                "What time is check-in?",
                "Check-in was smooth"
            ]
        )
    ]


# Wellness Monitoring Endpoints
@router.get("/wellness/alerts", response_model=List[WellnessAlert])
async def get_wellness_alerts(
    status: Optional[str] = Query(None, description="Filter by status: pending, acknowledged, resolved"),
    severity: Optional[str] = Query(None, description="Filter by severity: LOW, MEDIUM, HIGH, CRITICAL"),
    hours: int = Query(24, description="Hours to look back"),
    db: AsyncSession = Depends(get_db)
):
    """Get wellness alerts from guest interactions"""
    # Sample wellness alerts
    alerts = [
        WellnessAlert(
            alert_id="alert_001",
            guest_id="guest_004",
            guest_name="Vikram Singh",
            room_number="405",
            alert_level="CRITICAL",
            message="I fell down and hurt my leg, need help immediately",
            recommended_action="Dispatch security/manager immediately. Contact emergency services if needed.",
            requires_immediate_attention=True,
            timestamp=datetime.utcnow() - timedelta(minutes=10),
            status="pending"
        ),
        WellnessAlert(
            alert_id="alert_002", 
            guest_id="guest_005",
            guest_name="Meera Patel",
            room_number="308",
            alert_level="HIGH",
            message="I'm feeling very anxious and scared, can someone help?",
            recommended_action="Send staff member for wellness check within 5 minutes.",
            requires_immediate_attention=True,
            timestamp=datetime.utcnow() - timedelta(hours=1),
            status="acknowledged"
        ),
        WellnessAlert(
            alert_id="alert_003",
            guest_id="guest_006", 
            guest_name="Arjun Gupta",
            room_number="506",
            alert_level="MEDIUM",
            message="I'm not feeling well today, a bit dizzy",
            recommended_action="Check-in within 15 minutes. Offer assistance if needed.",
            requires_immediate_attention=False,
            timestamp=datetime.utcnow() - timedelta(hours=3),
            status="resolved"
        )
    ]
    
    # Apply filters
    if status:
        alerts = [a for a in alerts if a.status == status]
    if severity:
        alerts = [a for a in alerts if a.alert_level == severity]
    
    return alerts


@router.post("/wellness/alerts/{alert_id}/acknowledge")
async def acknowledge_wellness_alert(
    alert_id: str,
    notes: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Acknowledge a wellness alert"""
    return {
        "status": "acknowledged",
        "alert_id": alert_id,
        "acknowledged_at": datetime.utcnow().isoformat(),
        "notes": notes
    }


@router.post("/wellness/alerts/{alert_id}/resolve")
async def resolve_wellness_alert(
    alert_id: str,
    resolution_notes: str,
    db: AsyncSession = Depends(get_db)
):
    """Mark a wellness alert as resolved"""
    return {
        "status": "resolved",
        "alert_id": alert_id,
        "resolved_at": datetime.utcnow().isoformat(),
        "resolution_notes": resolution_notes
    }


# Export and Reporting
@router.get("/export/sentiment")
async def export_sentiment_data(
    format: str = Query("csv", description="Export format: csv, json"),
    days: int = Query(7, description="Days of data to export"),
    db: AsyncSession = Depends(get_db)
):
    """Export sentiment analysis data"""
    return {
        "export_url": f"/downloads/sentiment_export_{datetime.utcnow().strftime('%Y%m%d')}.{format}",
        "status": "generating",
        "estimated_completion": (datetime.utcnow() + timedelta(minutes=2)).isoformat()
    }


# Real-time Metrics
@router.get("/realtime/metrics")
async def get_realtime_metrics(db: AsyncSession = Depends(get_db)):
    """Get real-time analytics metrics"""
    return {
        "current_active_chats": 12,
        "messages_last_hour": 156,
        "avg_sentiment_last_hour": 0.72,
        "wellness_alerts_last_hour": 2,
        "staff_response_time_avg": "2.3 minutes",
        "ai_resolution_rate": 0.87,
        "timestamp": datetime.utcnow().isoformat()
    }