from datetime import datetime
import uuid

from groq import Groq
from pydantic import BaseModel, Field
from typing import List, Literal
from dotenv import load_dotenv
import os
import json
import tasks_db_manager as db_module

SHORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ai_context.md")

load_dotenv()
client = Groq(api_key=os.environ['GROQ_API_KEY'])

Subject = Literal["Nature Inspired Engineering(NIE)", "Problem Solving and Algorithmic Thinking(PSAT)", "Fundamentals of Electrical Engineering(FEE)", "Foundations of Indian Heritage(FIH)", "Technical Communication (English)", "Other"]
ActivityTag = Literal["research", "reading", "writing", "ppt_making",
                      "practice", "revision", "lab_work", "fieldwork", "Other"]

def decomposition(usr_prmpt:str):

  today = datetime.now().date()
  weekday = today.strftime("%A")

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

  with open(file=SHORT,mode="r",encoding="utf-8") as file:
      ai_context = file.read()


  prompt = f"""
    CURRENT DATE: {today.isoformat()} ({weekday})

    DATE RULES:
    - Resolve relative dates using the current date.
    - Today/tomorrow mean the corresponding calendar dates.
    - This week = current Monday-Sunday; next week = following Monday-Sunday.
    - End of this week/next week = respective Sunday.
    - "Next [weekday]" means its next occurrence.
    - Never assume an unspecified deadline is tomorrow.
    - Never invent deadlines when information is insufficient.
    - Preserve explicitly stated dates.
    - Use YYYY-MM-DDTHH:MM:SS format; date-only deadlines use 23:59:00.

    TASK RULES:
    - Use the provided context to estimate realistic work durations.
    - Account for recurring activities and supplied time estimates.
    - Break larger tasks into manageable subtasks.
    - Keep subtasks belonging to the same assignment under the same deadline.

    USER CONTEXT:
    {ai_context}

    USER INPUT:
    {usr_prmpt}
    """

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
