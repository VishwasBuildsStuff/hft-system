from pydantic import BaseModel, Field

class BlueprintIn(BaseModel): name: str=Field(min_length=1,max_length=200); source_code: str=Field(min_length=1)
class QuestionIn(BaseModel):
    question_text: str=Field(min_length=5); subject: str; unit: int=Field(ge=1,le=20); marks: int=Field(gt=0,le=100); difficulty: str; question_type: str; course_outcome: int=Field(ge=1,le=20); topic: str=""; answer: str=""; explanation: str=""
class CompileIn(BaseModel): source_code: str; blueprint_id: int|None=None
class GenerateIn(CompileIn): seed: int=42
