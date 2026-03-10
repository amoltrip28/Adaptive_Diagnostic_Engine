from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Any
from datetime import datetime, timezone
from bson import ObjectId

class PyObjectId(str):
    @classmethod
    def __get_pydantic_core_schema__(
            cls, _source_type: Any, _handler: Any
    ) -> Any:
        from pydantic_core import core_schema
        return core_schema.union_schema([
            core_schema.is_instance_schema(ObjectId),
            core_schema.str_schema()
        ])

class QuestionModel(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    text: str = Field(..., description="The question text")
    options: List[str] = Field(..., description="Available multiple choice options")
    correct_answer: str = Field(..., description="The exact string of the correct option")
    difficulty: float = Field(..., ge=0.1, le=1.0, description="Question 0.1 to 1.0 difficulty")
    topic: str = Field(..., description="E.g., Algebra, Vocabulary")
    tags: List[str] = Field(default_factory=list, description="Array of specific tags")

    model_config = ConfigDict(
        populate_by_name=True,
        json_encoders={ObjectId: str}
    )

class AnswerRecord(BaseModel):
    question_id: str
    is_correct: bool
    difficulty: float
    topic: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserSessionModel(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    student_id: str = Field(default="anonymous", description="Identifier for the student")
    ability_score: float = Field(default=0.5, description="IRT estimated ability")
    questions_answered: int = Field(default=0, description="Total questions answered this session")
    history: List[AnswerRecord] = Field(default_factory=list, description="History of answers")
    is_active: bool = Field(default=True, description="Whether the test is ongoing")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    
    model_config = ConfigDict(
        populate_by_name=True,
        json_encoders={ObjectId: str}
    )
