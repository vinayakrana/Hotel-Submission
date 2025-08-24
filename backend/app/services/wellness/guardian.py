import asyncio
import json
from typing import Literal

from ..agent_service import agent_service, ModelSuite, AgentResponse
from ..system_prompts.wellness import LIGHT_MODEL_PROMPT, HEAVY_MODEL_PROMPT
from ..output_structures.wellness_schema import WellnessOutput
class WellnessGuardianAgent:
    """
    A two-layer analysis tool that uses a light model for triage
    and a heavy model for deep analysis of guest wellness messages.
    """

    async def analyze(self, text: str) -> WellnessOutput:
        """
        Analyzes a given text using a two-layer AI approach.

        Args:
            text: The user-provided text message to analyze.

        Returns:
            A WellnessOutput object containing comprehensive wellness analysis.
        """
        # --- Layer 1: Information Gathering (Light Model) ---
        triage_response: AgentResponse = await agent_service.generate_response(
            prompt=LIGHT_MODEL_PROMPT.format(text=text),
            suite=ModelSuite.LIGHT
        )
        
        try:
            triage_data = json.loads(triage_response.content)
            classification = triage_data.get("classification", "NEUTRAL")
            keywords = triage_data.get("keywords", [])
        except (json.JSONDecodeError, AttributeError):
            classification = "NEUTRAL"
            keywords = []
            triage_data = {"classification": "NEUTRAL", "keywords": []}

        # If the situation is not a concern, return a low-risk assessment immediately.
        if classification == "NEUTRAL":
            return WellnessOutput(
                alert_level='LOW',
                keywords_found=[],
                confidence_score=0.9,
                recommended_action='No action required. Continue standard monitoring.',
                response_message='Thank you for your message. How can I assist you today?',
                requires_immediate_attention=False,
                summary='User message is neutral or conversational.'
            )

        # --- Layer 2: Analysis & Action (Heavy Model) ---
        analysis_response: AgentResponse = await agent_service.generate_response(
            prompt=HEAVY_MODEL_PROMPT.format(
                text=text,
                classification=classification,
                keywords=", ".join(keywords)
            ),
            suite=ModelSuite.HEAVY,
            with_structured_output=WellnessOutput
        )
        
        # Try structured output first
        if analysis_response.structured_output:
            return analysis_response.structured_output
            
        # Fallback to JSON parsing
        try:
            final_data = json.loads(analysis_response.content)
            # Map old schema to new schema
            return WellnessOutput(
                alert_level=final_data.get('critical_rating', 'MEDIUM'),
                keywords_found=keywords,
                confidence_score=0.8,
                recommended_action=final_data.get('action', 'Review message manually'),
                response_message='I understand your concern. Let me get someone to help you right away.',
                requires_immediate_attention=final_data.get('critical_rating') in ['HIGH', 'CRITICAL'],
                summary=final_data.get('summary', 'Wellness concern detected')
            )
        except (json.JSONDecodeError, TypeError) as e:
            # Fallback if the heavy model fails to produce valid output
            print(f"Guardian analysis failed: {e}")
            return WellnessOutput(
                alert_level='MEDIUM',
                keywords_found=keywords,
                confidence_score=0.3,
                recommended_action=f'AI analysis failed. Manually review this message: "{text}"',
                response_message='Thank you for reaching out. Let me connect you with someone who can help.',
                requires_immediate_attention=True,
                summary='Could not automatically analyze message - requires manual review.'
            )

wellness_guardian_tool = WellnessGuardianAgent()