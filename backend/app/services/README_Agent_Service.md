# Agent Service Documentation

The Agent Service is a comprehensive multi-provider AI system built with LangChain that provides intelligent responses for the Hotel Concierge application. It supports multiple AI providers with different model performance tiers.

## Overview

The Agent Service provides a unified interface to multiple AI providers:
- **Gemini** (Google AI)
- **GROQ** (Fast inference platform)
- **Mistral** (European AI provider)

Each provider offers three model suites:
- **Light**: Fast, lightweight models for simple queries
- **Heavy**: High-performance models for complex reasoning
- **Thinking**: Specialized reasoning models for analytical tasks

## Architecture

```
AgentService
├── BaseAgentProvider (Abstract)
│   ├── GeminiAgentProvider
│   ├── GroqAgentProvider
│   └── MistralAgentProvider
├── Model Configurations
├── Response Handling
└── Fallback Management
```

## Model Suites

### Light Suite (Fast Responses)
- **Gemini**: `gemini-pro`
- **GROQ**: `llama3-8b-8192`
- **Mistral**: `mistral-small-latest`
- **Use Case**: Quick responses, simple queries, real-time chat

### Heavy Suite (Complex Reasoning)
- **Gemini**: `gemini-pro` (higher tokens)
- **GROQ**: `llama3-70b-8192`
- **Mistral**: `mistral-large-latest`
- **Use Case**: Complex planning, detailed analysis, multi-step reasoning

### Thinking Suite (Analytical Tasks)
- **Gemini**: `gemini-pro` (lower temperature)
- **GROQ**: `deepseek-r1-distill-llama-70b`
- **Mistral**: `mistral-medium-latest`
- **Use Case**: Problem-solving, analytical thinking, structured reasoning

## Configuration

### Environment Variables

```bash
# API Keys
GROQ_API_KEY=your-groq-api-key-here
GEMINI_API_KEY=your-google-gemini-api-key-here
MISTRAL_API_KEY=your-mistral-api-key-here

# Agent Configuration
DEFAULT_AGENT_SUITE=light
AGENT_TIMEOUT=30
AGENT_MAX_RETRIES=3
```

### Model Configuration

Each model is configured with:
- `model_name`: Specific model identifier
- `max_tokens`: Maximum response length
- `temperature`: Creativity/randomness (0.0-1.0)
- `timeout`: Request timeout in seconds
- `description`: Human-readable description

## Usage Examples

### Basic Usage

```python
from app.services.agent_service import agent_service, ModelSuite

# Simple response
response = await agent_service.generate_response(
    prompt="Hello, I need help with room service",
    suite=ModelSuite.LIGHT
)
print(response.content)
```

### Advanced Usage with Context

```python
# With hotel context and guest information
response = await agent_service.generate_response(
    prompt="I want to book a romantic dinner",
    system_message="You are a hotel concierge assistant",
    suite=ModelSuite.HEAVY,
    context={
        "guest_name": "John Doe",
        "room_number": "504",
        "guest_preferences": {"cuisine": "Italian"}
    }
)
```

### Multi-Provider Comparison

```python
# Get responses from all available providers
responses = await agent_service.generate_multiple_responses(
    prompt="Recommend local attractions",
    suite=ModelSuite.LIGHT
)

for response in responses:
    print(f"{response.provider.value}: {response.content}")
```

### Provider-Specific Requests

```python
from app.services.agent_service import Provider

# Use specific provider
response = await agent_service.generate_response(
    prompt="Complex travel itinerary planning",
    suite=ModelSuite.THINKING,
    preferred_provider=Provider.GROQ
)
```

## Integration with Chat System

The Agent Service is integrated into the chat WebSocket system:

```python
# In chat.py
async def generate_ai_response(message: str, guest: Guest) -> dict:
    system_message = "You are an AI hotel concierge assistant..."
    
    context = {
        "guest_name": guest.name,
        "guest_preferences": guest.preferences or {}
    }

    agent_response = await agent_service.generate_response(
        prompt=message,
        system_message=system_message,
        suite=ModelSuite.LIGHT,
        context=context
    )
    
    return {
        "content": agent_response.content,
        "metadata": {
            "provider": agent_response.provider.value,
            "model": agent_response.model,
            "response_time": agent_response.response_time
        }
    }
```

## Response Format

```python
@dataclass
class AgentResponse:
    content: str                    # Generated response text
    provider: Provider              # Which provider was used
    model: str                      # Specific model name
    suite: ModelSuite              # Model suite used
    tokens_used: Optional[int]      # Number of tokens consumed
    response_time: Optional[float]  # Response time in seconds
    confidence: Optional[float]     # Response confidence score
    metadata: Dict[str, Any]        # Additional metadata
    timestamp: datetime             # When response was generated
```

## Error Handling and Fallbacks

The Agent Service implements automatic fallback mechanisms:

1. **Provider Fallback**: If the preferred provider fails, automatically tries others
2. **Graceful Degradation**: Falls back to simpler responses if all providers fail
3. **Timeout Handling**: Respects configured timeouts for each provider
4. **Error Logging**: Comprehensive error logging for debugging

### Fallback Order
1. GROQ (fastest inference)
2. Gemini (reliable and versatile)
3. Mistral (European alternative)

## Performance Considerations

### Speed Comparison
- **GROQ**: Fastest inference (< 1 second typical)
- **Gemini**: Medium speed (1-3 seconds typical)
- **Mistral**: Variable speed (1-5 seconds typical)

### Cost Considerations
- Each provider has different pricing models
- Light models are generally more cost-effective
- Heavy models provide better quality but at higher cost

### Caching Strategy
- Implement response caching for repeated queries
- Cache at the service level, not provider level
- Consider user context when caching

## Monitoring and Analytics

### Key Metrics
- Response times per provider
- Token usage and costs
- Success/failure rates
- User satisfaction scores

### Logging
```python
logger.info(f"Successfully generated response using {provider} ({suite})")
logger.warning(f"Provider {provider} failed: {error}")
logger.error(f"All providers failed. Last error: {error}")
```

## Testing

Use the provided test utilities:

```bash
# Run agent service tests
python -m app.utils.agent_examples
```

This will test:
- Basic chat functionality
- Different model suites
- Provider comparisons
- Hotel-specific scenarios
- Configuration validation

## Extending the Agent Service

### Adding New Providers

1. Create a new provider class inheriting from `BaseAgentProvider`
2. Implement the `_create_llm_instance` method
3. Define model configurations for each suite
4. Add to the `AgentService` initialization

```python
class NewAIProvider(BaseAgentProvider):
    def _create_llm_instance(self, config: ModelConfig):
        return NewAILangChainModel(
            api_key=self.api_key,
            model=config.model_name,
            # ... other parameters
        )
```

### Adding New Model Suites

1. Add new suite to `ModelSuite` enum
2. Update all provider configurations
3. Update fallback logic if needed

## Security Considerations

- API keys are stored in environment variables only
- No API keys are logged or exposed in responses
- Rate limiting should be implemented at the application level
- User inputs are sanitized before sending to AI providers

## Troubleshooting

### Common Issues

1. **No providers available**: Check API key configuration
2. **Slow responses**: Consider using lighter model suites
3. **High costs**: Monitor token usage and implement caching
4. **Provider failures**: Check API status and rate limits

### Debug Mode

Enable detailed logging:
```python
import logging
logging.getLogger('app.services.agent_service').setLevel(logging.DEBUG)
```

This provides detailed information about:
- Provider selection logic
- Request/response timing
- Error details and fallback attempts
- Token usage tracking