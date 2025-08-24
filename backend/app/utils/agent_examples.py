"""
Agent Service Usage Examples and Test Utilities
Demonstrates how to use the Agent Service module in different scenarios
"""

import asyncio
from typing import Dict, Any
from app.services.agent_service import agent_service, ModelSuite, Provider
from app.core.config import settings


async def test_basic_chat():
    """Test basic chat functionality with the agent service"""
    print("=== Testing Basic Chat ===")
    
    try:
        response = await agent_service.generate_response(
            prompt="Hello! I'm a hotel guest and I'd like to know about your room service options.",
            system_message="You are a helpful hotel concierge assistant.",
            suite=ModelSuite.LIGHT
        )
        
        print(f"Provider: {response.provider.value}")
        print(f"Model: {response.model}")
        print(f"Response: {response.content}")
        print(f"Response Time: {response.response_time}s")
        print(f"Tokens Used: {response.tokens_used}")
        print()
        
    except Exception as e:
        print(f"Error: {e}")


async def test_different_suites():
    """Test different model suites (light, heavy, thinking)"""
    print("=== Testing Different Model Suites ===")
    
    prompt = "I need help planning a complex itinerary for a 3-day business trip with cultural activities."
    
    for suite in [ModelSuite.LIGHT, ModelSuite.HEAVY, ModelSuite.THINKING]:
        try:
            print(f"\nTesting {suite.value} suite:")
            response = await agent_service.generate_response(
                prompt=prompt,
                suite=suite,
                system_message="You are a hotel concierge specializing in travel planning."
            )
            
            print(f"Provider: {response.provider.value}")
            print(f"Model: {response.model}")
            print(f"Response Time: {response.response_time}s")
            print(f"Response Preview: {response.content[:100]}...")
            
        except Exception as e:
            print(f"Error with {suite.value}: {e}")


async def test_provider_comparison():
    """Test multiple providers for the same prompt"""
    print("=== Testing Provider Comparison ===")
    
    prompt = "What are the best local restaurants near the hotel?"
    
    try:
        responses = await agent_service.generate_multiple_responses(
            prompt=prompt,
            suite=ModelSuite.LIGHT,
            system_message="You are a knowledgeable hotel concierge with local expertise."
        )
        
        print(f"Generated {len(responses)} responses:")
        for i, response in enumerate(responses, 1):
            print(f"\n{i}. {response.provider.value} ({response.model}):")
            print(f"   Time: {response.response_time}s")
            print(f"   Preview: {response.content[:80]}...")
            
    except Exception as e:
        print(f"Error: {e}")


async def test_hotel_concierge_scenarios():
    """Test specific hotel concierge scenarios"""
    print("=== Testing Hotel Concierge Scenarios ===")
    
    scenarios = [
        {
            "name": "Room Service Order",
            "prompt": "I'd like to order room service. What's available?",
            "context": {"room_number": "504", "guest_name": "John Doe", "time": "dinner"}
        },
        {
            "name": "Local Recommendations", 
            "prompt": "Can you recommend some good restaurants for a romantic dinner?",
            "context": {"guest_preferences": {"cuisine": "Italian", "budget": "upscale"}}
        },
        {
            "name": "Booking Modification",
            "prompt": "I need to extend my stay by two more nights. How can I do that?",
            "context": {"current_checkout": "2025-08-25", "room_type": "Deluxe Suite"}
        },
        {
            "name": "Hotel Information",
            "prompt": "What time does the spa close and what services do you offer?",
            "context": {"guest_type": "premium", "stay_duration": "3_nights"}
        }
    ]
    
    for scenario in scenarios:
        try:
            print(f"\n--- {scenario['name']} ---")
            
            response = await agent_service.generate_response(
                prompt=scenario["prompt"],
                context=scenario["context"],
                suite=ModelSuite.LIGHT,
                system_message="""You are an expert hotel concierge AI assistant. 
                Provide helpful, accurate, and professional responses to guest inquiries.
                Always maintain a friendly and service-oriented tone."""
            )
            
            print(f"Provider: {response.provider.value}")
            print(f"Response: {response.content}")
            
        except Exception as e:
            print(f"Error in {scenario['name']}: {e}")


async def test_configuration_info():
    """Display current agent service configuration"""
    print("=== Agent Service Configuration ===")
    
    try:
        info = agent_service.get_model_info()
        
        print(f"Available Providers: {info['available_providers']}")
        print(f"Default Suite: {info['default_suite']}")
        
        print("\nProvider Configurations:")
        for provider, config in info['provider_configs'].items():
            print(f"\n{provider.upper()}:")
            for suite, suite_config in config['suites'].items():
                print(f"  {suite}: {suite_config['model']}")
                print(f"    Description: {suite_config['description']}")
                print(f"    Max Tokens: {suite_config['max_tokens']}")
                print(f"    Temperature: {suite_config['temperature']}")
                
    except Exception as e:
        print(f"Error getting configuration: {e}")


async def run_all_tests():
    """Run all agent service tests"""
    print("🤖 Agent Service Test Suite")
    print("=" * 50)
    
    # Check if any providers are configured
    available_providers = agent_service.get_available_providers()
    if not available_providers:
        print("❌ No AI providers configured!")
        print("Please set your API keys in the .env file:")
        print("- GROQ_API_KEY")
        print("- GEMINI_API_KEY (for Gemini)")
        print("- MISTRAL_API_KEY")
        return
    
    print(f"✅ Found {len(available_providers)} configured providers")
    
    # Run configuration info first
    await test_configuration_info()
    print("\n" + "=" * 50)
    
    # Run all tests
    test_functions = [
        test_basic_chat,
        test_different_suites,
        test_provider_comparison,
        test_hotel_concierge_scenarios
    ]
    
    for test_func in test_functions:
        try:
            await test_func()
            print("\n" + "-" * 30)
        except Exception as e:
            print(f"❌ Test {test_func.__name__} failed: {e}")
            print("\n" + "-" * 30)


# Usage example for integrating agent service in other modules
async def get_concierge_response(
    guest_message: str, 
    guest_context: Dict[str, Any] = None,
    use_heavy_model: bool = False
) -> Dict[str, Any]:
    """
    Utility function for getting concierge responses
    This shows how other modules should integrate with the agent service
    """
    
    system_prompt = """You are an AI hotel concierge assistant. Provide helpful, 
    professional, and friendly responses to guest inquiries. Always maintain 
    excellent customer service standards."""
    
    # Choose model suite based on complexity
    suite = ModelSuite.HEAVY if use_heavy_model else ModelSuite.LIGHT
    
    try:
        response = await agent_service.generate_response(
            prompt=guest_message,
            system_message=system_prompt,
            suite=suite,
            context=guest_context or {}
        )
        
        return {
            "success": True,
            "message": response.content,
            "metadata": {
                "provider": response.provider.value,
                "model": response.model,
                "response_time": response.response_time,
                "tokens_used": response.tokens_used
            }
        }
        
    except Exception as e:
        return {
            "success": False,
            "message": "I apologize, but I'm having trouble processing your request right now. Please try again or contact our human staff for assistance.",
            "error": str(e)
        }


if __name__ == "__main__":
    # Run tests directly
    asyncio.run(run_all_tests())