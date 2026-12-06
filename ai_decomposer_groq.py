from datetime import datetime
import uuid

from groq import Groq
from pydantic import BaseModel, Field
from typing import List, Literal
from dotenv import load_dotenv
import os
import json
import tasks_db_manager as db_module

load_dotenv()
client = Groq(api_key=os.environ['GROQ_API_KEY'])

Subject = Literal["Nature Inspired Engineering(NIE)", "Problem Solving and Algorithmic Thinking(PSAT)", "Fundamentals of Electrical Engineering(FEE)", "Foundations of Indian Heritage(FIH)", "Technical Communication (English)", "Other"]
ActivityTag = Literal["research", "reading", "writing", "ppt_making",
                      "practice", "revision", "lab_work", "fieldwork", "Other"]

class Task(BaseModel):
    subject: Subject = Field(description="Course this task belongs to. Pick the closest match from the allowed values.")
    parent_task: str = Field(description="Name of the overall assignment or goal this task belongs to, e.g. 'FEE record submission'. Never a generic word like 'Academic' or 'Homework'.")
    task_name: str = Field(description="Short name of this specific piece of work, e.g. 'Write experiment 6 record'. Should differ from parent_task unless the assignment has only one piece.")
    deadline: str = Field(description="Deadline formatted exactly as YYYY-MM-DDTHH:MM:SS, e.g. 2026-10-10T23:59:00. If only a date is known, use 23:59:00 as the time and use the date of the previous day of the deadline date.")
    mins_dedicated: int = Field(description="Realistic total minutes of focused work for a first-year student, as a whole number rounded to the nearest 15.")
    tags: List[ActivityTag] = Field(description="1 to 3 kinds of work this task involves, chosen only from the allowed values. If the tag doesn't fit, use 'Other' and explain in the task_name or parent_task.")

class AllTasks(BaseModel):
    tasks: List[Task]

def make_strict(schema: dict) -> dict:
    if schema.get("type") == "object":
        schema["additionalProperties"] = False
        if "properties" in schema:
            for prop_schema in schema["properties"].values():
                make_strict(prop_schema)
    if "$defs" in schema:
        for def_schema in schema["$defs"].values():
            make_strict(def_schema)
    return schema



prompt = """NIE Final Assignment Deadline - 16th October:
Rubrics:
* *1. Biological Inspiration & Taxonomy*
  * Taxonomy & Organism Profile
  * Biological Principle & Strategy
  * Understanding Feature (Biomimicry Feature)
  * Secondary Features of Same Species
* *2. Problem Statement & Engineering Methodology*
  * The Problem Being Solved
  * Biomimetic Method
  * Working Principle
  * System Logic / Pseudocode
* *3. Literature Survey, Advancements & Research Gaps*
  * Timeline & History
  * Recent Advancements & Theories
  * Research Gaps
* *4. Applications, Performance & Business Viability*
  * Applications & Fields Where Deployed
  * Performance Analysis (Advantages vs. Limitations & Challenges)
  * Business Model & Market Viability ("The Business Side")
  * Future Scope for Improvement
* *5. Ethics, Sustainability & Ecosystem Impact*
  * Ethical Considerations
  * Environmental & Ecosystem Impact
* *6. Team Ownership & Governance*
  * *Individual Contribution Mentioning*
* *7. Visual Documentation, Demo & References*
  * Visual Documentation
  * Prototype / Demonstration Media
  * References
Have to make presentation, report, poster of this

FIH 29th Oct - Assignment:
Rubrics:
Assignment 1: Comparative Study of Cultural Elements
Deadline: 29 October 2026
Choose ANY TWO cultural elements and undertake a comparative study based on fieldwork.
You may choose a diachronic approach — examining how a cultural element has changed
over time; OR a synchronic approach — comparing similar cultural elements across two
communities, regions, or social groups.
This is an individual assignment.
Fieldwork Requirements
• At least 2 interviews with people connected to the cultural practice.
• Participant observation — observe and, where appropriate, participate in the practice.
• At least 1 small group discussion with relevant participants/community members.
• Record your observations and key points from the fieldwork.
PPT Format
1. Title & Introduction — What did you choose and why?
2. The Two Cultural Elements — Brief introduction to each.
3. Context — Community, region, history, or background.
4. Methodology — Interviews, participant observation, and group discussion.
5. Fieldwork Findings — What did you observe and learn?
6. Comparison — Main similarities and differences.
7. Change & Continuity — What has changed and what has remained?
8. Community Perspectives — What did people say?
9. Photographs/Field Documentation.
10. Conclusion & References.
• 8–10 slides
• Presentation: 5–7 minutes
Important: Your own fieldwork must form the basis of the presentation.

Yet to choose elements

English 15th (Thursday ) Technical presentation on a topic - read research paper, understand problems faced and propose solutions. 6 slide.
+ I've NIE viva on Monday which covers all 5 assignments + NIE class happenings. So I need to prepare for that for two days a bit rigourously."""

schema = AllTasks.model_json_schema()
schema = make_strict(schema)

response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[{"role": "user", "content": prompt}],
    response_format={
        "type": "json_schema",
        "json_schema": {
            "name": "task_decomposition",
            "strict": True,
            "schema": schema
        }
    }
)

result = AllTasks.model_validate_json(response.choices[0].message.content)

group_ids = {}
for task in result.tasks:
    if task.parent_task not in group_ids:
      group_ids[task.parent_task] = str(uuid.uuid4())

    db_module.insert_task(
        group_ids[task.parent_task],
        task.parent_task,
        task.task_name,
        datetime.fromisoformat(task.deadline),
        task.mins_dedicated,
    )

#print(result)

db_module