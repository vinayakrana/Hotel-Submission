"""
Master Agent - Multi-agent framework orchestrator
=================================================

This is the primary agent that end users interact with. It uses the global
agent_service as the base LLM and coordinates with specialized agents based
on user intent and context.
"""

from typing import Dict, Any, Optional, List
from datetime import datetime, date
import logging
from enum import Enum
import re

from .agent_service import agent_service, ModelSuite, Provider, AgentResponse
from .hotel_concierge_agent import hotel_concierge_agent
from .sentiments import SentimentAgent
from .wellness import WellnessGuardianAgent

logger = logging.getLogger(__name__)


class AgentType(str, Enum):
    """Available specialized agents"""
    MASTER = "master"
    HOTEL_CONCIERGE = "hotel_concierge"
    SENTIMENT = "sentiment"
    WELLNESS = "wellness"


class MasterAgent:
    """
    Master orchestrator agent that routes user requests to specialized agents
    and provides unified responses using the global agent_service as base LLM.
    """
    
    def __init__(self):
        # Use global agent service as base LLM
        self.base_llm = agent_service
        
        # Initialize specialized agents
        self.hotel_agent = hotel_concierge_agent
        self.sentiment_agent = SentimentAgent()
        self.wellness_agent = WellnessGuardianAgent()
        
        # Master system prompt
        self.system_prompt = """
You are the Master AI Concierge for a luxury hotel. You coordinate with specialized AI agents to provide comprehensive guest service.

Your role is to:
1. Understand user intent and route to appropriate specialized agents
2. Provide direct responses for general queries
3. Combine insights from multiple agents when needed
4. Ensure all responses are helpful, accurate, and hotel-focused

Available specialized agents:
- Hotel Concierge: Room bookings, services, amenities, hotel operations
- Sentiment Analysis: Detect guest emotions and satisfaction levels  
- Wellness Guardian: Monitor guest wellbeing and safety concerns

Always prioritize guest satisfaction and provide personalized, professional service.
"""
        
        logger.info("Master Agent initialized with multi-agent framework")
    
    def _analyze_intent(self, user_message: str) -> Dict[str, Any]:
        """Analyze user message to determine intent and routing"""
        message_lower = user_message.lower()
        
        # Keywords for different agent routing
        hotel_keywords = ['room', 'book', 'reservation', 'service', 'amenity', 'restaurant', 'spa', 'price', 'available']
        wellness_keywords = ['help', 'emergency', 'urgent', 'problem', 'issue', 'sick', 'hurt', 'danger', 'safety']
        sentiment_keywords = ['feedback', 'complaint', 'review', 'satisfaction', 'disappointed', 'excellent', 'terrible']
        
        # Determine primary agent
        agents_needed = []
        
        if any(keyword in message_lower for keyword in hotel_keywords):
            agents_needed.append(AgentType.HOTEL_CONCIERGE)
        
        if any(keyword in message_lower for keyword in wellness_keywords):
            agents_needed.append(AgentType.WELLNESS)
        
        if any(keyword in message_lower for keyword in sentiment_keywords):
            agents_needed.append(AgentType.SENTIMENT)
        
        # Default to master if no specific routing needed
        if not agents_needed:
            agents_needed.append(AgentType.MASTER)
        
        return {
            'primary_agent': agents_needed[0],
            'agents_needed': agents_needed,
            'requires_wellness_check': AgentType.WELLNESS in agents_needed,
            'requires_sentiment_analysis': True,  # Always analyze sentiment
            'message_urgency': 'high' if AgentType.WELLNESS in agents_needed else 'normal'
        }
    
    async def process_message(
        self,
        user_message: str,
        guest_id: Optional[int] = None,
        guest_email: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process user message through the multi-agent framework
        
        Returns comprehensive response with agent insights
        """
        try:
            # Analyze intent and determine routing
            intent_analysis = self._analyze_intent(user_message)
            
            # Always run sentiment analysis
            sentiment_result = await self.sentiment_agent.analyze(user_message)
            
            # Initialize response structure
            response_data = {
                'user_message': user_message,
                'timestamp': datetime.now().isoformat(),
                'intent_analysis': intent_analysis,
                'sentiment': sentiment_result,
                'agent_responses': {},
                'final_response': None,
                'wellness_alert': None
            }
            
            # Route to primary agent
            primary_agent = intent_analysis['primary_agent']
            
            if primary_agent == AgentType.HOTEL_CONCIERGE:
                # Use hotel concierge agent
                hotel_response = await self.hotel_agent.chat_response(
                    guest_message=user_message,
                    guest_id=guest_id,
                    guest_email=guest_email,
                    include_context=True
                )
                response_data['agent_responses']['hotel_concierge'] = hotel_response
                response_data['final_response'] = hotel_response
                
            elif primary_agent == AgentType.WELLNESS:
                # Process through wellness guardian
                # FIX 1: Added 'await'
                wellness_result = await self.wellness_agent.analyze(user_message)
                response_data['wellness_alert'] = wellness_result
                
                # Generate appropriate response based on wellness level
                # FIX 2: Accessed attribute directly with .alert_level
                if wellness_result.alert_level in ['HIGH', 'CRITICAL']:
                    # Emergency response
                    emergency_response = await self.base_llm.generate_response(
                        prompt=f"A guest has sent an urgent message that may indicate a safety or wellness concern: '{user_message}'. Provide an immediate, helpful, and professional response that prioritizes their wellbeing.",
                        system_message=self.system_prompt + "\n\nThis is an URGENT wellness concern. Prioritize guest safety and direct them to appropriate help immediately.",
                        suite=ModelSuite.HEAVY
                    )
                    response_data['final_response'] = emergency_response
                else:
                    # Regular wellness-aware response
                    wellness_response = await self.base_llm.generate_response(
                        prompt=user_message,
                        system_message=self.system_prompt + f"\n\nWellness context: {wellness_result}",
                        suite=ModelSuite.LIGHT
                    )
                    response_data['final_response'] = wellness_response
                
            else:
                # Use master agent (base LLM) for general queries
                master_response = await self.base_llm.generate_response(
                    prompt=user_message,
                    system_message=self.system_prompt,
                    suite=ModelSuite.LIGHT,
                    context=context
                )
                response_data['final_response'] = master_response
            
            # Store agent responses
            response_data['agent_responses']['master'] = response_data['final_response']
            
            logger.info(f"Processed message through {primary_agent} agent with sentiment: {sentiment_result.sentiment_class}") # Also corrected this to use the object attribute
            return response_data
            
        except Exception as e:
            logger.error(f"Error in master agent processing: {e}")
            
            # Fallback response
            fallback_response = await self.base_llm.generate_response(
                prompt=user_message,
                system_message="You are a helpful hotel concierge assistant. Provide a professional response to the guest.",
                suite=ModelSuite.LIGHT
            )
            
            return {
                'user_message': user_message,
                'timestamp': datetime.now().isoformat(),
                'error': str(e),
                'final_response': fallback_response,
                'agent_responses': {'fallback': fallback_response}
            }
    async def get_simple_response(
        self,
        user_message: str,
        guest_id: Optional[int] = None,
        guest_email: Optional[str] = None
    ) -> AgentResponse:
        """
        Get a simple response for basic chat (lightweight version)
        """
        try:
            # Quick intent check
            if any(keyword in user_message.lower() for keyword in ['room', 'book', 'service', 'restaurant', 'spa']):
                # Use hotel agent
                return await self.hotel_agent.chat_response(
                    guest_message=user_message+" Please provide a concise and helpful response.",
                    guest_id=guest_id,
                    guest_email=guest_email,
                    # preferred_provider=Provider.GEMINI,
                    suite=ModelSuite.HEAVY
                )
            else:
                # Use base LLM
                return await self.base_llm.generate_response(
                    prompt=user_message+" Please provide a concise and helpful response.",
                    system_message=self.system_prompt,
                    suite=ModelSuite.LIGHT,
                    # preferred_provider=Provider.GROQ,
                )
                
        except Exception as e:
            logger.error(f"Error in simple response: {e}")
            raise
    
    def get_agent_status(self) -> Dict[str, Any]:
        """Get status of all agents in the framework"""
        return {
            'master_agent': 'active',
            'base_llm_providers': self.base_llm.get_available_providers(),
            'hotel_concierge': {
                'status': 'active',
                'tools_available': len(self.hotel_agent.get_available_tools())
            },
            'sentiment_agent': {'status': 'active'},
            'wellness_agent': {'status': 'active'},
            'initialized_at': datetime.now().isoformat()
        }


# Global master agent instance
master_agent = MasterAgent()


# Convenience functions for easy API integration
async def chat_with_guest(
    message: str,
    guest_id: Optional[int] = None,
    guest_email: Optional[str] = None,
    simple_mode: bool = True
) -> Dict[str, Any]:
    """
    Main function for guest chat interactions
    
    Args:
        message: Guest message
        guest_id: Guest ID for personalization
        guest_email: Guest email for lookup
        simple_mode: If True, returns simple response; if False, returns full multi-agent analysis
    
    Returns:
        Response dict with agent insights or simple AgentResponse
    """
    if simple_mode:
        response = await master_agent.get_simple_response(message, guest_id, guest_email)
        return {
            'response': response.content,
            'provider': response.provider.value,
            'model': response.model,
            'timestamp': response.timestamp.isoformat()
        }
    else:
        """
        {
                'user_message': user_message,
                'timestamp': datetime.now().isoformat(),
                'intent_analysis': intent_analysis,
                'sentiment': sentiment_result,
                'agent_responses': {},
                'final_response': None,
                'wellness_alert': None
            }
        """
        the_response  = await master_agent.process_message(message, guest_id, guest_email)
        response = {
            'response': the_response['final_response'].content,
            'provider': the_response['final_response'].provider.value,
            'model': the_response['final_response'].model,
            'timestamp': the_response['final_response'].timestamp.isoformat()
        }
        return response


async def handle_room_request(
    check_in: date,
    check_out: date,
    guests: int = 1,
    guest_message: Optional[str] = None
) -> AgentResponse:
    """Handle room-specific requests through hotel agent"""
    return await master_agent.hotel_agent.room_inquiry(
        check_in_date=check_in,
        check_out_date=check_out,
        guests=guests
    )


def get_system_status() -> Dict[str, Any]:
    """Get overall system status"""
    return master_agent.get_agent_status()