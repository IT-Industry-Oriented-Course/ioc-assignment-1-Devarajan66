# ---------------------------------------------------
# OPENAI FUNCTION-CALLING CLINICAL WORKFLOW AGENT
# ---------------------------------------------------

import os
import requests
import json
import datetime
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain.agents import create_openai_functions_agent
from langchain.tools import StructuredTool

# ---------------------------------------------------
# LOAD ENV VARIABLES
# ---------------------------------------------------
load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError("❌ OPENAI_API_KEY not found in .env file")


# ---------------------------------------------------
# SAFETY GUARDRAILS
# ---------------------------------------------------
def safety_check(user_input: str):
    banned = ["diagnose", "treat", "prescribe", "dose", "symptom"]
    if any(word in user_input.lower() for word in banned):
        raise ValueError("❌ Medical advice not allowed. Only workflow automation is supported.")
    return True


# ---------------------------------------------------
# AUDIT LOG
# ---------------------------------------------------
def log_action(action, payload):
    entry = {
        "timestamp": str(datetime.datetime.now()),
        "action": action,
        "payload": payload
    }

    with open("audit_log.json", "a") as f:
        f.write(json.dumps(entry) + "\n")


# ---------------------------------------------------
# TOOL FUNCTIONS
# ---------------------------------------------------
def search_patient(name: str):
    """Search patient by name"""
    log_action("search_patient", {"name": name})
    return requests.post("http://localhost:8000/search_patient",
                         json={"name": name}).json()


def check_insurance_eligibility(patient_id: str, department: str):
    """Check patient insurance eligibility"""
    log_action("check_insurance_eligibility", {"patient_id": patient_id, "department": department})
    return requests.post("http://localhost:8000/check_insurance",
                         json={"patient_id": patient_id, "department": department}).json()


def find_available_slots(department: str, date_range: dict):
    """Find available appointment slots"""
    log_action("find_available_slots", {"department": department, "date_range": date_range})
    return requests.post("http://localhost:8000/find_slots",
                         json={
                             "department": department,
                             "start": date_range["start"],
                             "end": date_range["end"]
                         }).json()


def book_appointment(patient_id: str, department: str, slot: str):
    """Book appointment for patient"""
    log_action("book_appointment", {"patient_id": patient_id, "department": department, "slot": slot})
    return requests.post("http://localhost:8000/book_appointment",
                         json={
                             "patient_id": patient_id,
                             "department": department,
                             "slot": slot
                         }).json()


# ---------------------------------------------------
# REGISTER TOOLS
# ---------------------------------------------------
tools = [
    StructuredTool.from_function(search_patient),
    StructuredTool.from_function(check_insurance_eligibility),
    StructuredTool.from_function(find_available_slots),
    StructuredTool.from_function(book_appointment)
]


# ---------------------------------------------------
# OPENAI MODEL INITIALIZATION
# ---------------------------------------------------
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0
)

# Create function-calling agent
# Create function-calling agent
agent = create_openai_functions_agent(
    llm=llm,
    tools=tools
)



# ---------------------------------------------------
# MAIN EXECUTION METHOD
# ---------------------------------------------------
def run_agent(user_input: str, dry_run: bool = False):
    safety_check(user_input)

    if dry_run:
        return {"dry_run": True, "plan": agent.plan(user_input)}

    return agent.invoke({"input": user_input})


# ---------------------------------------------------
# RUN IN TERMINAL
# ---------------------------------------------------
if __name__ == "__main__":
    print("OpenAI Clinical Workflow Agent ready. Type a query:")
    while True:
        try:
            user_query = input(">> ")
            result = run_agent(user_query)
            print("\nRESULT:", result, "\n")

        except ValueError as ve:
            print(ve)
        except Exception as e:
            print(f"❌ Error: {e}")
