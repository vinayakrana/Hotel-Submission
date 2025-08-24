from ..agent_service import agent_service, ModelSuite, AgentResponse
from ..output_structures.sentiment_schema import SentimentOutput
from ..system_prompts.sentiment import SENTIMENT_ANALYSIS_PROMPT
from ..cache import cache_service

class SentimentAgent:

    @staticmethod
    async def analyze(text: str) -> SentimentOutput:
        """Analyze sentiment of guest message with caching"""
        agent_type = "sentiment"
        model_suite = "light"
        
        # Check cache first
        cached_result = await cache_service.lookup(
            message=text,
            agent_type=agent_type,
            model_suite=model_suite,
            output_class=SentimentOutput
        )
        
        if cached_result:
            return cached_result
        
        # Cache miss - run LLM
        response: AgentResponse = await agent_service.generate_response(
            prompt=SENTIMENT_ANALYSIS_PROMPT.format(text=text),
            suite=ModelSuite.LIGHT,
            with_structured_output=SentimentOutput
        )
        
        result = None
        if response.structured_output:
            result = response.structured_output
        else:
            # Fallback: try to parse manually if structured output fails
            try:
                print(response.content.replace("```", ""))
                result = SentimentOutput.parse_raw(response.content.strip("```"))
            except Exception as e:
                print(f"Failed to parse structured output: {response.content}. Error {e} occurred. Line: {e.__traceback__.tb_lineno}")
                result = SentimentOutput(
                    sentiment_class="neutral",
                    score=0.0,
                    reason="Could not parse LLM output due to unexpected format."
                )
        
        # Store result in cache
        await cache_service.store(
            message=text,
            output=result,
            agent_type=agent_type,
            model_suite=model_suite
        )
        
        return result