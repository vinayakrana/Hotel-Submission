"""
Chat Routes - Master Agent integration for guest conversations
============================================================

Handles guest chat interactions using the Master Agent system with:
- Real-time hotel data access via tools
- Multi-agent coordination (hotel_concierge, sentiment, wellness)
- Authentication and context management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from datetime import datetime, date
import logging

from app.api.v1.auth import get_current_user
from app.services import master_agent, chat_with_guest, get_system_status

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["Chat"])

# Pydantic Models
class ChatMessage(BaseModel):
    message: str
    context: Optional[Dict[str, Any]] = None

class SimpleChatResponse(BaseModel):
    response: str
    provider: str
    model: str
    timestamp: str
    guest_id: Optional[str] = None

class FullChatResponse(BaseModel):
    user_message: str
    timestamp: str
    intent_analysis: Dict[str, Any]
    sentiment: Dict[str, Any]
    agent_responses: Dict[str, Any]
    final_response: Dict[str, Any]
    wellness_alert: Optional[Dict[str, Any]] = None

class RoomInquiry(BaseModel):
    check_in_date: str  # ISO format date
    check_out_date: str  # ISO format date
    guests: int = 1
    preferences: Optional[Dict[str, Any]] = None

class ServiceRequest(BaseModel):
    service_category: Optional[str] = None
    guest_preferences: Optional[Dict[str, Any]] = None

# Chat Endpoints
@router.post("/message", response_model=SimpleChatResponse)
async def send_chat_message(
    chat_data: ChatMessage,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Send a chat message to the Master Agent (simple mode)
    Uses Master Agent to coordinate with hotel_concierge, sentiment, and wellness agents
    """
    try:
        guest_id = current_user['id']
        guest_email = current_user['email']
        
        # Use Master Agent in simple mode for fast responses
        response_data = await chat_with_guest(
            message=chat_data.message,
            guest_id=guest_id,
            guest_email=guest_email,
            simple_mode=True  # Fast response mode
        )
        
        logger.info(f"✅ Chat response generated for guest {guest_email}")
        
        return SimpleChatResponse(
            response=response_data['response'],
            provider=response_data['provider'],
            model=response_data['model'],
            timestamp=response_data['timestamp'],
            guest_id=guest_id
        )
        
    except Exception as e:
        logger.error(f"❌ Error in chat message: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process chat message"
        )

@router.post("/message/detailed", response_model=FullChatResponse)
async def send_detailed_chat_message(
    chat_data: ChatMessage,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Send a chat message with full multi-agent analysis
    Returns comprehensive response with sentiment, wellness, and intent analysis
    """
    try:
        guest_id = current_user['id']
        guest_email = current_user['email']
        
        # Use Master Agent in full mode for complete analysis
        response_data = await chat_with_guest(
            message=chat_data.message,
            guest_id=guest_id,
            guest_email=guest_email,
            simple_mode=False  # Full multi-agent analysis
        )
        
        logger.info(f"✅ Detailed chat response generated for guest {guest_email}")
        
        return FullChatResponse(**response_data)
        
    except Exception as e:
        logger.error(f"❌ Error in detailed chat message: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process detailed chat message"
        )

@router.post("/room-inquiry")
async def handle_room_inquiry(
    room_data: RoomInquiry,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Handle room availability inquiries using Hotel Concierge Agent
    """
    try:
        # Convert string dates to date objects
        check_in = date.fromisoformat(room_data.check_in_date)
        check_out = date.fromisoformat(room_data.check_out_date)
        
        # Use Master Agent's room inquiry function
        response = await master_agent.hotel_agent.room_inquiry(
            check_in_date=check_in,
            check_out_date=check_out,
            guests=room_data.guests,
            room_preferences=room_data.preferences
        )
        
        logger.info(f"✅ Room inquiry handled for guest {current_user['email']}")
        
        return {
            "response": response.content,
            "provider": response.provider.value,
            "model": response.model,
            "check_in_date": room_data.check_in_date,
            "check_out_date": room_data.check_out_date,
            "guests": room_data.guests,
            "timestamp": datetime.now().isoformat()
        }
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid date format: {e}"
        )
    except Exception as e:
        logger.error(f"❌ Error in room inquiry: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process room inquiry"
        )

@router.post("/service-recommendation")
async def get_service_recommendation(
    service_data: ServiceRequest,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Get service recommendations using Hotel Concierge Agent
    """
    try:
        guest_id = current_user['id']
        
        # Use Master Agent's service recommendation function
        response = await master_agent.hotel_agent.service_recommendation(
            guest_id=guest_id,
            service_category=service_data.service_category,
            guest_preferences=service_data.guest_preferences
        )
        
        logger.info(f"✅ Service recommendation generated for guest {current_user['email']}")
        
        return {
            "response": response.content,
            "provider": response.provider.value,
            "model": response.model,
            "category": service_data.service_category,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ Error in service recommendation: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate service recommendation"
        )

@router.post("/booking-assistance")
async def get_booking_assistance(
    chat_data: ChatMessage,
    current_user: Dict[str, Any] = Depends(get_current_user),
    confirmation_code: Optional[str] = None
):
    """
    Handle booking-related inquiries and assistance
    """
    try:
        guest_id = current_user['id']
        
        # Use Master Agent's booking assistance function
        response = await master_agent.hotel_agent.booking_assistance(
            guest_query=chat_data.message,
            confirmation_code=confirmation_code,
            guest_id=guest_id
        )
        
        logger.info(f"✅ Booking assistance provided for guest {current_user['email']}")
        
        return {
            "response": response.content,
            "provider": response.provider.value,
            "model": response.model,
            "confirmation_code": confirmation_code,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ Error in booking assistance: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to provide booking assistance"
        )

# Direct MasterBot Chat Endpoint
@router.post("/ai")
async def chat_with_masterbot(
    chat_data: ChatMessage,
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """
    Direct chat with MasterBot - Simple interface for authenticated users
    User sends JWT token and message, gets AI response back
    """
    try:
        guest_id = current_user['id']
        guest_email = current_user['email']
        
        # Use Master Agent for AI chat response
        response_data = await chat_with_guest(
            message=chat_data.message,
            guest_id=guest_id,
            guest_email=guest_email,
            simple_mode=False  # Fast response mode
        )
        
        logger.info(f"✅ MasterBot response generated for user {guest_email}")
        print(response_data)
        return {
            "response": response_data['response'],
            "provider": response_data['provider'],
            "model": response_data['model'],
            "timestamp": response_data['timestamp'],
            "user_id": guest_id
        }
        
    except Exception as e:
        logger.error(
            f"❌ Error in MasterBot chat: {type(e).__name__}: {e} | Args: {getattr(e, 'args', None)} | Details: {getattr(e, '_', None)}"
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process chat with MasterBot"
        )

# System status endpoints
@router.get("/status")
async def get_chat_system_status():
    """
    Get status of the chat system and all agents
    """
    try:
        status_data = get_system_status()
        
        # Add additional chat-specific status
        status_data['chat_system'] = {
            'status': 'active',
            'endpoints': {
                '/chat/message': 'Simple chat responses',
                '/chat/message/detailed': 'Full multi-agent analysis',
                '/chat/room-inquiry': 'Room availability queries',
                '/chat/service-recommendation': 'Service suggestions',
                '/chat/booking-assistance': 'Booking help and status'
            }
        }
        
        return status_data
        
    except Exception as e:
        logger.error(f"❌ Error getting chat system status: {e}")
        raise HTTPException(status_code=500, detail="Failed to get system status")

@router.get("/tools")
async def get_available_tools(
    current_admin: Dict[str, Any] = Depends(get_current_user)  # Admin only for security
):
    """
    Get list of available hotel management tools (Admin only)
    """
    try:
        tools = master_agent.hotel_agent.get_available_tools()
        hotel_status = master_agent.hotel_agent.get_hotel_status()
        
        return {
            "available_tools": tools,
            "total_tools": len(tools),
            "hotel_status": hotel_status,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ Error getting available tools: {e}")
        raise HTTPException(status_code=500, detail="Failed to get tools information")