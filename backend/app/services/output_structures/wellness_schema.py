from pydantic import BaseModel, Field
from typing import Literal, List

class WellnessOutput(BaseModel):
    """Wellness analysis output schema"""
    alert_level: Literal['LOW', 'MEDIUM', 'HIGH', 'CRITICAL'] = Field(
        description="Severity level of the wellness concern"
    )
    keywords_found: List[str] = Field(
        description="List of concerning keywords detected in the message"
    )
    confidence_score: float = Field(
        description="Confidence in the analysis from 0.0 to 1.0"
    )
    recommended_action: str = Field(
        description="Specific action recommendation for hotel staff"
    )
    response_message: str = Field(
        description="Caring response message to send to the guest"
    )
    requires_immediate_attention: bool = Field(
        description="Whether immediate staff intervention is needed"
    )
    summary: str = Field(
        description="Brief summary of the wellness concern identified"
    )