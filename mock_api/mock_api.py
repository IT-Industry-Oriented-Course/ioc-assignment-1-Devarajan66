from fastapi import FastAPI

app = FastAPI()

# Mock patient DB
PATIENT_DB = {
    "Ravi Kumar": {
        "patient_id": "P001",
        "name": "Ravi Kumar",
        "dob": "1980-02-11"
    }
}

@app.post("/search_patient")
def search_patient(name: str):
    return PATIENT_DB.get(name, {})

@app.post("/check_insurance")
def check_insurance(patient_id: str, department: str):
    return {
        "eligible": True,
        "co_pay": 200
    }

@app.post("/find_slots")
def find_slots(department: str, start: str, end: str):
    return {
        "slots": [
            "2025-01-20T10:00:00",
            "2025-01-20T11:00:00"
        ]
    }

@app.post("/book_appointment")
def book_appointment(patient_id: str, department: str, slot: str):
    return {
        "appointment_id": "A9821",
        "patient_id": patient_id,
        "department": department,
        "slot": slot,
        "status": "CONFIRMED"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
