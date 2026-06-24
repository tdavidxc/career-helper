# career-helper

Designing a system that uses LangGraph to help with modifying a job application based on the role profile.


**Dependencies:**

$ pip install langgraph langchain-ollama langchain-core pydantic pydantic-settings

**To run:**

$ python -m main --cv data/my_cv.json --jd data/job_description.txt --output output/tailored_cv.txt

Then Modify job_description.txt to your required role description and my_cv.json to your personal CV.

The resulting tailored CV will appear in /app/output/tailored_cv.txt


**Designing Notes:**

Building of with an initial prototype which can:

1. Take Job description input
2. Take a user profile input
3. Prompt optimisation from both the inputs to limit token useage
4. Generate a Cover Letter

Further improvements can include things like:

* CV tailoring
* STAR question generation
* Role-fit explanations
* Interview Preparation workflow
* A feedback loop
* Application Tracking for each job

Project Structure:

* .env
* .gitignore
* README.md #this file
* pyproject.toml
* LICENSE
* app/
  * _ _ init _ _.py
  * main.py #CLI entry point to run the graph
  * config.py #API keys, model selection, parameters etc.
  * graph.py #The core LangGraph State, Nodes, Edge routing
  * prompts.py #Prompt templates (possibly as strings)
  * schemas.py #Pydantic models for State, UserProfile and JobDescription
  * llm.py #Initialisation of the LLM model/s
* data/
  * my_cv.json #my cv
  * job_description.txt #raw txt format of the target job description
* tests/
  * ...
* docs/
  * ...

Utilising ollama qwen3:8b as a local LLM for the project, but with LangGraph's modular structure, the LLMs can be switched out later for any online with APIs as required.

## Credits/Acknowledgements:

This project is entirely made with the help of OpenAI's ChatGPT and Anthropic's Claude.

**The intention of this project is to learn and understand the fundamentals of the LangGraph library to see first-hand what are example use cases and structured workflows of a prototype model.**

### This project uses code and ideas adapted from the following sources

Pydantic: https://pydantic.dev/docs/validation/latest/concepts/models/
