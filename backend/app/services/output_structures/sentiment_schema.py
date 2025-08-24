from pydantic import BaseModel, Field

class SentimentOutput(BaseModel):
    sentiment_class: str = Field(description="Sentiment class: positive, negative, or neutral")
    score: float = Field(description="Sentiment score from -1.0 to 1.0")
    reason: str = Field(description="One-sentence summary of reasoning")