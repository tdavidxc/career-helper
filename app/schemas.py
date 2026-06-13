#Pydantic models for State, UserProfile and Job Description
#The three states can be defined with pydantic models with optional fields
from pydantic import BaseModel, Field
from typing import Optional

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
    skills_learned: Optional[list[str]]
    description: Optional[str] = None



#input models
class UserProfile(BaseModel):
    #the my_cv.json that is parsed
    name: str
    email: str
    location: str
    linkedin: str
    summary: Optional[str] = None
    skills: list[str] = Field(default_factory=list)
    experience: list[dict] = Field(default_factory=list)
    education: list[dict] = Field(default_factory=list)
    academic_projects: list[dict] = Field(default_factory=list)
    #Ill add more once this basic struture is proven to work

class JobDescruption(BaseModel):
    #the job description that is parsed
    raw_text: str #so that the nodes can refer back to the original if needed
    required_skills: Optional[list[str]] = None #Llms fill this in after parsing the raw text
    desired_skills: Optional[list[str]] = None #same as required_skills
    key_responsibilities: Optional[list[str]] = None #same as required_skills



#LangGraph State
class GraphState(BaseModel):
    #for every node in the LangGraph, these are the steps that are taken to process the data and output the final result
    user_profile: Optional[UserProfile] = None
    job_description: Optional[JobDescruption] = None
    matched_skills: Optional[list[str]] = None
    tailored_summary: Optional[str] = None #uses the matched_skills to generate a tailored summary for the user
    tailored_experience: Optional[str] = None #uses the matched_skills to generate a tailored experience for the user
    tailored_projects: Optional[str] = None #uses the matched_skills to generate a tailored
    tailored_cover_letter: Optional[str] = None
    error: Optional[str] = None #allows the graph to avoid crashing and instead returns errors with an error handling node
