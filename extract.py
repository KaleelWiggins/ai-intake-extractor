import json
from typing import Literal, Optional
from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError
import anthropic

load_dotenv()
# max_retries: the SDK retries rate limits / server errors with exponential backoff
client = anthropic.Anthropic(max_retries=3, timeout=30.0)

class Intake(BaseModel):
    intent: Literal["booking", "pricing_question", "complaint", "reschedule", "other"]
    urgency: Literal["low", "medium", "high"]
    customer_name: Optional[str]
    phone: Optional[str]
    email: Optional[str]
    summary: str
    next_action: str

SCHEMA = Intake.model_json_schema()

def extract(email_text: str) -> Intake:
    last_error = None
    for attempt in range(2):  # one extra try if the output fails validation
        msg = client.messages.create(
            model="claude-haiku-5-5",
            max_tokens=500,
            system="Extract customer request details. Use null for anything not stated. Never invent contact info.",
            tools=[{"name": "record_intake", "description": "Save the structured intake record.", "input_schema": SCHEMA}],
            tool_choice={"type": "tool", "name": "record_intake"},
            messages=[{"role": "user", "content": email_text}],
        )
        block = next((b for b in msg.content if b.type == "tool_use"), None)
        try:
            return Intake.model_validate(block.input if block else {})
        except ValidationError as e:
            last_error = e
    raise ValueError(f"Model output failed validation: {last_error}")

if __name__ == "__main__":
    sample = "hey its marcus, need my truck detailed before saturday if u can, its pretty bad lol. call me 803-555-0142"
    print(extract(sample).model_dump_json(indent=2))