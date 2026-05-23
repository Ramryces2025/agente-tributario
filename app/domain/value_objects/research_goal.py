from pydantic import BaseModel, Field


class ResearchGoal(BaseModel):
    goal: str = Field(min_length=10)
    tax_year: str = Field(default="2024")
