from pydantic import BaseModel, EmailStr, Field, conlist, conint
from typing import List, Optional,Annotated
from pydantic import field_validator

# Auth
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    is_admin: bool = False

class TokenResponse(BaseModel):
    accessToken: str

# Questions
class QuestionCreate(BaseModel):
    text: str = Field(min_length=5, max_length=500)
    options: Annotated[List[str], Field(min_length=2, max_length=8)]
    correct_index: Annotated[int, Field(ge=0)]

    @field_validator("correct_index")
    def check_index(cls, v, info):
        options = info.data.get("options")
        if options and v >= len(options):
            raise ValueError("correct_index must be within options range")
        return v
    
class QuestionUpdate(BaseModel):
    text: Optional[str] = Field(default=None, min_length=5, max_length=500)
    options: Optional[Annotated[List[str], Field(min_length=2, max_length=8)]] = None
    correct_index:  Annotated[int, Field(ge=0)] = None

class QuestionOut(BaseModel):
    id: int
    text: str
    options: List[str]

    class Config:
        from_attributes = True

class QuestionAdminOut(BaseModel):
    id: int
    text: str
    options: List[str]
    correct_index: int

    class Config:
        from_attributes = True

# Quiz
class QuizOut(BaseModel):
    questions: List[QuestionOut]

class QuizSubmission(BaseModel):
    
    answers: List[dict] 

class QuizResultOut(BaseModel):
    score: int
    total: int
    correct_answers: List[dict]  