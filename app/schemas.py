#Pydantic models for State, UserProfile and Job Description
#The three states can be defined with pydantic models with optional fields
from pydantic import BaseModel, Field, field_validator
from typing import Any, Optional

#CV sub models
class Education(BaseModel):
    institution: str
    degree: str
    start_date: str
    end_date: Optional[str] = None
    grade: Optional[str] = None
    description: Optional[str] = None

class Experience(BaseModel):
    company: str
    position: str
    location: Optional[str] = None
    start_date: str 
    end_date: Optional[str] = None
    description: Optional[str] = None

class AcademicProject(BaseModel):
    title: str
    skills_learned: Optional[list[str]] = None
    description: Optional[str] = None

    @field_validator("skills_learned", mode="before")
    @classmethod
    def split_comma_string(cls, v):
        # my_cv.json stores this as a comma-separated string, not a list
        if isinstance(v, str):
            return [s.strip() for s in v.split(",") if s.strip()]
        return v



#input models
class UserProfile(BaseModel):
    #the my_cv.json that is parsed
    name: str
    email: str
    location: str
    linkedin: str
    phone: Optional[str] = None
    summary: Optional[str] = None
    skills: list[str] = Field(default_factory=list)

    experience: list[Experience] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    academic_projects: list[AcademicProject] = Field(default_factory=list)
    #Ill add more once this basic struture is proven to work

class JobDescription(BaseModel):
    #the job description that is parsed
    raw_text: str #so that the nodes can refer back to the original if needed
    required_skills: Optional[list[str]] = None #Llms fill this in after parsing the raw text
    desirable_skills: Optional[list[str]] = None #same as required_skills
    key_responsibilities: Optional[list[str]] = None #same as required_skills



#LangGraph State
class GraphState(BaseModel):
    #for every node in the LangGraph, these are the steps that are taken to process the data and output the final result
    user_profile: Optional[UserProfile] = None
    job_description: Optional[JobDescription] = None

    matched_skills: Optional[list[str]] = None

    tailored_summary: Optional[str] = None #uses the matched_skills to generate a tailored summary for the user
    tailored_experience: list[dict[str,Any]] = Field(default_factory=list) #uses the matched_skills to generate a tailored experience for the user
    tailored_projects: list[dict[str,Any]] = Field(default_factory=list) #uses the matched_skills to generate a tailored

    final_cv_text: Optional[str] = None
    tailored_cover_letter: Optional[str] = None

    error: Optional[str] = None #allows the graph to avoid crashing and instead returns errors with an error handling node
