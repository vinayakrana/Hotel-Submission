from ..agent_service import agent_service, ModelSuite, AgentResponse
from ..output_structures.wellness_schema import WellnessOutput
from ..system_prompts.wellness import WELLNESS_ANALYSIS_PROMPT
from ..cache import cache_service

class WellnessAgent:

    @staticmethod
    async def analyze(text: str) -> WellnessOutput:
        """Analyze guest message for wellness concerns with caching"""
        agent_type = "wellness"
        model_suite = "light"
        
        # Check cache first
        cached_result = await cache_service.lookup(
            message=text,
            agent_type=agent_type,
            model_suite=model_suite,
            output_class=WellnessOutput
        )
        
        if cached_result:
            return cached_result
        
        # Cache miss - run LLM
        response: AgentResponse = await agent_service.generate_response(
            prompt=WELLNESS_ANALYSIS_PROMPT.format(text=text),
            suite=ModelSuite.LIGHT,
            with_structured_output=WellnessOutput
        )
        
        result = None
        if response.structured_output:
            result = response.structured_output
        else:
            # Fallback: try to parse manually if structured output fails
            try:
                print(response.content.replace("```", ""))
                result = WellnessOutput.parse_raw(response.content.strip("```"))
            except Exception as e:
                print(f"Failed to parse structured output: {response.content}. Error {e} occurred. Line: {e.__traceback__.tb_lineno}")
                result = WellnessOutput(
                    alert_level="LOW",
                    keywords_found=[],
                    confidence_score=0.0,
                    recommended_action="Review message manually - AI analysis failed",
                    response_message="Thank you for your message. How can I assist you today?",
                    requires_immediate_attention=False,
                    summary="Could not analyze message due to parsing error."
                )
        
        # Store result in cache
        await cache_service.store(
            message=text,
            output=result,
            agent_type=agent_type,
            model_suite=model_suite
        )
        
        return result