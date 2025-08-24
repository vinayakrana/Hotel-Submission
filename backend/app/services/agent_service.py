"""
Agent Service - Multi-provider AI agent system with LangChain integration
Supports Gemini, GROQ, and Mistral APIs with light, heavy, and thinking model suites
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import Dict, List, Optional, Any, Union, Type
import asyncio
from dataclasses import dataclass
from datetime import datetime
import logging

# Pydantic for structured output
from pydantic import BaseModel

# LangChain imports
from langchain.schema import BaseMessage, HumanMessage, SystemMessage, AIMessage
from langchain.callbacks.base import BaseCallbackHandler
from langchain.schema.runnable import Runnable

# Provider-specific imports
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_mistralai.chat_models import ChatMistralAI

from app.core.config import settings

logger = logging.getLogger(__name__)

MAX_TOKEN = 10000

class ModelSuite(str, Enum):
    """Model performance categories"""
    LIGHT = "light"      # Fast, lightweight models for simple tasks
    HEAVY = "heavy"      # High-performance models for complex reasoning
    THINKING = "thinking" # Specialized reasoning models (e.g., DeepSeek)

class Provider(str, Enum):
    """AI Provider categories"""
    GEMINI = "gemini"
    GROQ = "groq"
    MISTRAL = "mistral"


@dataclass
class ModelConfig:
    """Configuration for AI models"""
    provider: Provider
    model_name: str
    max_tokens: int = MAX_TOKEN
    temperature: float = 0.7
    timeout: int = 30
    supports_streaming: bool = True
    cost_per_token: float = 0.0  # For cost tracking
    description: str = ""
    supports_structured_output: bool = False  # Whether model supports structured output


@dataclass
class AgentResponse:
    """Standardized response from AI agents"""
    content: Union[str, BaseModel]  # Can be string or structured Pydantic model
    provider: Provider
    model: str
    suite: ModelSuite
    tokens_used: Optional[int] = None
    response_time: Optional[float] = None
    confidence: Optional[float] = None
    metadata: Dict[str, Any] = None
    timestamp: datetime = None
    structured_output: Optional[BaseModel] = None  # For structured responses
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()
        if self.metadata is None:
            self.metadata = {}


class AgentCallbackHandler(BaseCallbackHandler):
    """Custom callback handler for tracking agent performance"""
    
    def __init__(self):
        self.start_time = None
        self.tokens_used = 0
        self.errors = []
    
    def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], **kwargs) -> None:
        self.start_time = datetime.utcnow()
    
    def on_llm_end(self, response, **kwargs) -> None:
        if hasattr(response, 'llm_output') and response.llm_output:
            self.tokens_used = response.llm_output.get('token_usage', {}).get('total_tokens', 0)
    
    def on_llm_error(self, error: Exception, **kwargs) -> None:
        self.errors.append(str(error))
        logger.error(f"LLM Error: {error}")


class BaseAgentProvider(ABC):
    """Abstract base class for AI providers"""
    
    def __init__(self, api_key: str, model_configs: Dict[ModelSuite, ModelConfig]):
        self.api_key = api_key
        self.model_configs = model_configs
        self._llm_instances: Dict[ModelSuite, Runnable] = {}
    
    @abstractmethod
    def _create_llm_instance(self, config: ModelConfig) -> Runnable:
        """Create LangChain LLM instance for the provider"""
        pass
    
    def get_llm(self, suite: ModelSuite, with_structured_output: Optional[Type[BaseModel]] = None) -> Runnable:
        """Get or create LLM instance for the specified suite with optional structured output"""
        cache_key = f"{suite}_{with_structured_output.__name__ if with_structured_output else 'default'}"
        
        if cache_key not in self._llm_instances:
            if suite not in self.model_configs:
                raise ValueError(f"Model suite {suite} not configured for this provider")
            
            config = self.model_configs[suite]
            base_llm = self._create_llm_instance(config)
            
            # Apply structured output if requested and supported
            if with_structured_output and config.supports_structured_output:
                llm = base_llm.with_structured_output(with_structured_output)
            else:
                llm = base_llm
                
            self._llm_instances[cache_key] = llm
        
        return self._llm_instances[cache_key]
    
    async def generate_response(
        self, 
        messages: List[BaseMessage], 
        suite: ModelSuite,
        with_structured_output: Optional[Type[BaseModel]] = None,
        **kwargs
    ) -> AgentResponse:
        """Generate response using the specified model suite with optional structured output"""
        callback_handler = AgentCallbackHandler()
        try:
            llm = self.get_llm(suite, with_structured_output)
            config = self.model_configs[suite]
            start_time = datetime.utcnow()
            
            # Ensure callbacks are only passed once and remove invalid kwargs
            filtered_kwargs = {k: v for k, v in kwargs.items() if k != "callbacks"}
            
            response = await llm.ainvoke(messages, config={"callbacks": [callback_handler]}, **filtered_kwargs)
            end_time = datetime.utcnow()
            response_time = (end_time - start_time).total_seconds()
            
            # Handle structured vs regular response
            if with_structured_output and isinstance(response, BaseModel):
                # Structured output response
                content = response
                structured_output = response
            elif hasattr(response, 'content'):
                content = response.content
                structured_output = None
            else:
                content = str(response)
                structured_output = None
            
            return AgentResponse(
                content=content,
                provider=config.provider,
                model=config.model_name,
                suite=suite,
                tokens_used=callback_handler.tokens_used,
                response_time=response_time,
                structured_output=structured_output,
                metadata={
                    'temperature': config.temperature,
                    'max_tokens': config.max_tokens,
                    'errors': callback_handler.errors,
                    'structured_output_used': with_structured_output is not None
                }
            )
        except Exception as e:
            logger.error(f"Error generating response with {config.provider.value}: {e}")
            raise


class GeminiAgentProvider(BaseAgentProvider):
    """Google Gemini provider implementation"""
    
    def __init__(self, api_key: str):
        model_configs = {
            ModelSuite.LIGHT: ModelConfig(
                provider=Provider.GEMINI,
                model_name="gemini-2.5-flash",
                max_tokens=MAX_TOKEN,
                temperature=0.7,
                supports_structured_output=True,
                description="Fast Gemini model for general queries"
            ),
            ModelSuite.HEAVY: ModelConfig(
                provider=Provider.GEMINI,
                model_name="gemini-2.5-pro",
                max_tokens=MAX_TOKEN,
                temperature=0.5,
                supports_structured_output=True,
                description="Gemini Pro for complex reasoning"
            ),
            ModelSuite.THINKING: ModelConfig(
                provider=Provider.GEMINI,
                model_name="gemini-2.5-pro",
                max_tokens=1500,
                temperature=0.3,
                supports_structured_output=True,
                description="Gemini for analytical thinking"
            )
        }
        super().__init__(api_key, model_configs)
    
    def _create_llm_instance(self, config: ModelConfig) -> ChatGoogleGenerativeAI:
        return ChatGoogleGenerativeAI(
            google_api_key=self.api_key,
            model=config.model_name,
            max_tokens=config.max_tokens,
            temperature=config.temperature,
            request_timeout=config.timeout
        )


class GroqAgentProvider(BaseAgentProvider):
    """GROQ provider implementation"""
    
    def __init__(self, api_key: str):
        model_configs = {
            ModelSuite.LIGHT: ModelConfig(
                provider=Provider.GROQ,
                model_name="llama-3.3-70b-versatile",
                max_tokens=MAX_TOKEN,
                temperature=0.7,
                supports_structured_output=True,

                description="Fast Llama 3 8B on GROQ for quick responses"
            ),
            ModelSuite.HEAVY: ModelConfig(
                provider=Provider.GROQ,
                model_name="openai/gpt-oss-120b",
                max_tokens=MAX_TOKEN,
                temperature=0.5,
                supports_structured_output=True,

                description="Llama 3 70B for complex reasoning"
            ),
            ModelSuite.THINKING: ModelConfig(
                provider=Provider.GROQ,
                model_name="deepseek-r1-distill-llama-70b",
                max_tokens=1500,
                temperature=0.3,
                supports_structured_output=True,

                description="DeepSeek reasoning model on GROQ"
            )
        }
        super().__init__(api_key, model_configs)
    
    def _create_llm_instance(self, config: ModelConfig) -> ChatGroq:
        return ChatGroq(
            groq_api_key=self.api_key,
            model_name=config.model_name,
            max_tokens=config.max_tokens,
            temperature=config.temperature,
            request_timeout=config.timeout
        )


class MistralAgentProvider(BaseAgentProvider):
    """Mistral provider implementation"""
    
    def __init__(self, api_key: str):
        model_configs = {
            ModelSuite.LIGHT: ModelConfig(
                provider=Provider.MISTRAL,
                model_name="mistral-small-latest",
                max_tokens=MAX_TOKEN,
                temperature=0.7,
                supports_structured_output=True,

                description="Mistral Small for lightweight tasks"
            ),
            ModelSuite.HEAVY: ModelConfig(
                provider=Provider.MISTRAL,
                model_name="mistral-large-latest",
                max_tokens=MAX_TOKEN,
                temperature=0.5,
                supports_structured_output=True,

                description="Mistral Large for complex reasoning"
            ),
            ModelSuite.THINKING: ModelConfig(
                provider=Provider.MISTRAL,
                model_name="mistral-medium-latest",
                max_tokens=1500,
                temperature=0.3,
                supports_structured_output=True,

                description="Mistral Medium for analytical tasks"
            )
        }
        super().__init__(api_key, model_configs)
    
    def _create_llm_instance(self, config: ModelConfig) -> ChatMistralAI:
        return ChatMistralAI(
            mistral_api_key=self.api_key,
            model=config.model_name,
            max_tokens=config.max_tokens,
            temperature=config.temperature,
            timeout=config.timeout
        )


class AgentService:
    """
    Main Agent Service orchestrating multiple AI providers
    Provides unified interface with automatic fallbacks and load balancing
    """
    
    def __init__(self):
        self.providers: Dict[Provider, BaseAgentProvider] = {}
        self._initialize_providers()
        self.default_suite = ModelSuite(settings.DEFAULT_AGENT_SUITE)
        
        # Fallback order for providers
        self.fallback_order = [Provider.GROQ, Provider.GEMINI, Provider.MISTRAL]
        
        logger.info(f"Agent Service initialized with {len(self.providers)} providers")
    
    def _initialize_providers(self):
        """Initialize available providers based on configured API keys"""
        
        if settings.GEMINI_API_KEY:
            try:
                self.providers[Provider.GEMINI] = GeminiAgentProvider(settings.GEMINI_API_KEY)
                logger.info("Gemini provider initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini provider: {e}")
        
        if settings.GROQ_API_KEY:
            try:
                self.providers[Provider.GROQ] = GroqAgentProvider(settings.GROQ_API_KEY)
                logger.info("GROQ provider initialized")
            except Exception as e:
                logger.error(f"Failed to initialize GROQ provider: {e}")
        
        if settings.MISTRAL_API_KEY:
            try:
                self.providers[Provider.MISTRAL] = MistralAgentProvider(settings.MISTRAL_API_KEY)
                logger.info("Mistral provider initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Mistral provider: {e}")
        
        if not self.providers:
            logger.warning("No AI providers configured! Please check your API keys.")
    
    def get_available_providers(self) -> List[Provider]:
        """Get list of available providers"""
        return list(self.providers.keys())
    
    def get_available_suites(self, provider: Provider) -> List[ModelSuite]:
        """Get available model suites for a provider"""
        if provider in self.providers:
            return list(self.providers[provider].model_configs.keys())
        return []
    
    async def generate_response(
        self,
        prompt: str,
        system_message: str = None,
        suite: ModelSuite = None,
        preferred_provider: Provider = None,
        context: Dict[str, Any] = None,
        with_structured_output: Optional[Type[BaseModel]] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Generate AI response with automatic provider fallback
        
        Args:
            prompt: User input prompt
            system_message: System/instruction message
            suite: Model suite to use (light/heavy/thinking)
            preferred_provider: Preferred AI provider
            context: Additional context for the agent
            with_structured_output: Pydantic model class for structured output
            **kwargs: Additional parameters for the model
        
        Returns:
            AgentResponse with generated content and metadata
        """
        if not self.providers:
            raise RuntimeError("No AI providers available")
        
        # Use default suite if not specified
        if suite is None:
            suite = self.default_suite
        
        # Build message list
        messages = []
        
        if system_message:
            messages.append(SystemMessage(content=system_message))
        
        # Add context if provided
        if context:
            context_str = "\n".join([f"{k}: {v}" for k, v in context.items()])
            messages.append(SystemMessage(content=f"Context:\n{context_str}"))
        
        messages.append(HumanMessage(content=prompt))
        
        # Determine provider order
        provider_order = []
        if preferred_provider and preferred_provider in self.providers:
            provider_order.append(preferred_provider)
        
        # Add remaining providers in fallback order
        for provider in self.fallback_order:
            if provider in self.providers and provider not in provider_order:
                provider_order.append(provider)
        
        # Try providers in order
        last_error = None
        for provider in provider_order:
            try:
                agent_provider = self.providers[provider]
                
                # Check if provider supports the requested suite
                if suite not in agent_provider.model_configs:
                    logger.warning(f"Provider {provider} doesn't support suite {suite}, skipping")
                    continue
                
                response = await agent_provider.generate_response(messages, suite, with_structured_output=with_structured_output, **kwargs)
                logger.info(f"Successfully generated response using {provider} ({suite})")
                return response
                
            except Exception as e:
                logger.warning(f"Provider {provider} failed: {e} (File: {__file__}, Line: {e.__traceback__.tb_lineno})")
                last_error = e
                continue
        
        # All providers failed
        raise RuntimeError(f"All providers failed. Last error: {last_error}")
    
    async def generate_multiple_responses(
        self,
        prompt: str,
        providers: List[Provider] = None,
        suite: ModelSuite = None,
        system_message: str = None,
        **kwargs
    ) -> List[AgentResponse]:
        """Generate responses from multiple providers for comparison"""
        
        if providers is None:
            providers = self.get_available_providers()
        
        tasks = []
        for provider in providers:
            if provider in self.providers:
                task = self.generate_response(
                    prompt=prompt,
                    system_message=system_message,
                    suite=suite,
                    preferred_provider=provider,
                    **kwargs
                )
                tasks.append(task)
        
        # Execute all requests concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions and return successful responses
        responses = []
        for result in results:
            if isinstance(result, AgentResponse):
                responses.append(result)
            elif isinstance(result, Exception):
                logger.error(f"Provider failed: {result}")
        
        return responses
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about available models and their configurations"""
        info = {
            "available_providers": [p.value for p in self.get_available_providers()],
            "default_suite": self.default_suite.value,
            "provider_configs": {}
        }
        
        for provider_name, provider in self.providers.items():
            info["provider_configs"][provider_name.value] = {
                "suites": {
                    suite.value: {
                        "model": config.model_name,
                        "description": config.description,
                        "max_tokens": config.max_tokens,
                        "temperature": config.temperature
                    }
                    for suite, config in provider.model_configs.items()
                }
            }
        
        return info


# Global agent service instance
agent_service = AgentService()


# Example usage with structured output:
"""
from pydantic import BaseModel, Field
from typing import List

class HotelRecommendation(BaseModel):
    hotel_name: str = Field(description="Name of the recommended hotel")
    rating: float = Field(description="Hotel rating out of 5.0")
    price_range: str = Field(description="Price range (budget/mid-range/luxury)")
    amenities: List[str] = Field(description="List of key amenities")
    reason: str = Field(description="Why this hotel is recommended")

# Usage:
response = await agent_service.generate_response(
    prompt="Recommend a hotel in Paris for a family vacation",
    system_message="You are a helpful hotel concierge",
    suite=ModelSuite.LIGHT,
    with_structured_output=HotelRecommendation
)

# The response.content will be a HotelRecommendation pydantic model
# Access structured data: response.content.hotel_name, response.content.rating, etc.
"""
