#Prompt tempaltes as strings
#defining the different prompts to take in a string and return a string
#from each parsed input

#parsing the job description prompt
def parse_job_description_prompt(raw_jd: str) -> str:
    return f"""You are a recruitment analyst. Extract structured information from the job description below.
 
Return ONLY valid JSON with this exact structure:
{{
  "required_skills": ["skill1", "skill2"],
  "desirable_skills": ["skill1", "skill2"],
  "key_responsibilities": ["responsibility1", "responsibility2"]
}}
 
Do not include any explanation or markdown. Return raw JSON only.
 
Job Description:
{raw_jd}
"""


#matching skills prompt
def match_skills_prompt(cv_skills: list[str], required: list[str], desirable: list[str]) -> str:
    return f"""You are a CV analyst. Compare the candidate's skills against the job requirements.
 
Candidate skills:
{", ".join(cv_skills)}
 
Required skills from job:
{", ".join(required)}
 
Desirable skills from job:
{", ".join(desirable)}
 
Return ONLY valid JSON with this exact structure:
{{
  "matched_skills": ["skill1", "skill2"]
}}
 
Include skills from the candidate list that match or closely relate to the job requirements or desirable skills.
Do not include any explanation or markdown. Return raw JSON only.
"""
 
#creating a prompt from the matched skills, responsibilities and the original summary to get a tailored summary
def tailor_summary_prompt(
    original_summary: str,
    job_raw: str,
    matched_skills: list[str],
    responsibilities: list[str],
) -> str:
    return f"""You are a professional CV writer. Rewrite the candidate's summary to align with the target job.
 
Original summary:
{original_summary}
 
Target job description:
{job_raw}
 
Candidate's matched skills:
{", ".join(matched_skills)}
 
Key responsibilities of the role:
{chr(10).join(f"- {r}" for r in responsibilities)}
 
Rules:
- Keep it to 3-4 sentences maximum
- Use first-person implied tone (no "I")
- Highlight matched skills and relevant experience naturally
- Do not fabricate experience or skills not mentioned
- Return plain text only, no bullet points or headers
"""
 
#from the experience, skills and the raw description of the job, creating a prompt to tailor the experience section of the CV
def tailor_experience_prompt(
    experience: list[dict],
    job_raw: str,
    matched_skills: list[str],
    responsibilities: list[str],
) -> str:
    experience_text = ""
    for exp in experience:
        experience_text += f"""
Role: {exp['position']} at {exp['company']} ({exp['start_date']} - {exp['end_date']})
{exp['description']}
"""
 
    return f"""You are a professional CV writer. Rewrite the candidate's work experience bullet points to better align with the target job.
 
Original experience:
{experience_text}
 
Target job description:
{job_raw}
 
Candidate's matched skills:
{", ".join(matched_skills)}
 
Rules:
- Keep the same roles and companies — do not invent new ones
- Rewrite bullet points to emphasise relevance to the job
- Use strong action verbs (Developed, Implemented, Collaborated, Delivered)
- Keep each role to 3-4 bullet points maximum
- Return ONLY valid JSON with this structure:
{{
  "tailored_experience": [
    {{
      "position": "...",
      "company": "...",
      "start_date": "...",
      "end_date": "...",
      "bullets": ["bullet1", "bullet2", "bullet3"]
    }}
  ]
}}
Do not include any explanation or markdown. Return raw JSON only.
"""
 
 
def tailor_projects_prompt(
    projects: list[dict],
    job_raw: str,
    matched_skills: list[str],
    responsibilities: list[str],
) -> str:
    projects_text = ""
    for proj in projects:
        skills = proj.get("skills_learned") or []
        skills_str = ", ".join(skills) if isinstance(skills, list) else skills
        projects_text += f"""
Project: {proj['title']}
Skills: {skills_str}
Description: {proj['description']}
"""
 
    return f"""You are a professional CV writer. Rewrite the candidate's academic project descriptions to better align with the target job.
 
Original projects:
{projects_text}
 
Target job description:
{job_raw}
 
Candidate's matched skills:
{", ".join(matched_skills)}

Key responsibilities:
{chr(10).join(f"- {r}" for r in responsibilities)}
 
Rules:
- Keep the same project titles — do not invent new ones
- Highlight technical skills and outcomes relevant to the role
- Use strong action verbs
- Keep each project to 2-3 bullet points
- Return ONLY valid JSON with this structure:
{{
  "tailored_projects": [
    {{
      "title": "...",
      "bullets": ["bullet1", "bullet2"]
    }}
  ]
}}
Do not include any explanation or markdown. Return raw JSON only.
"""
 
 
def assemble_cv_prompt(state: dict) -> str:
    profile = state["user_profile"]
    summary = state["tailored_summary"]
    experience = state["tailored_experience"]
    projects = state["tailored_projects"]
 
    education_text = ""
    for edu in profile["education"]:
        education_text += f"\n{edu['degree']} — {edu['institution']} ({edu['start_date']} - {edu['end_date']})\n{edu['grade']}\n{edu['description']}\n"
 
    experience_text = ""
    for exp in experience:
        bullets = "\n".join(f"  - {b}" for b in exp["bullets"])
        experience_text += f"\n{exp['position']} at {exp['company']} ({exp['start_date']} - {exp['end_date']})\n{bullets}\n"
 
    projects_text = ""
    for proj in projects:
        bullets = "\n".join(f"  - {b}" for b in proj["bullets"])
        projects_text += f"\n{proj['title']}\n{bullets}\n"
 
    skills_text = ", ".join(profile["skills"])
 
    return f"""You are a professional CV formatter. Assemble the sections below into a clean, well-structured CV in plain text format.
 
--- CANDIDATE INFO ---
Name: {profile['name']}
Email: {profile['email']}
Phone: {profile['phone']}
Location: {profile['location']}
LinkedIn: {profile['linkedin']}
 
--- SUMMARY ---
{summary}
 
--- EXPERIENCE ---
{experience_text}
 
--- EDUCATION ---
{education_text}
 
--- ACADEMIC PROJECTS ---
{projects_text}
 
--- SKILLS ---
{skills_text}
 
Rules:
- Use clear section headers in ALL CAPS
- Keep formatting clean and ATS-friendly (no tables, no columns)
- Do not add or invent any information
- Return plain text only
"""