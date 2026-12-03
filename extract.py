import json
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

SCHEMA = {
    "type": "object",
    "properties": {
        "intent": {"type": "string", "enum": ["booking", "pricing_question", "complaint", "reschedule", "other"]},
        "urgency": {"type": "string", "enum": ["low", "medium", "high"]},
        "customer_name": {"type": ["string", "null"]},
        "phone": {"type": ["string", "null"]},
        "email": {"type": ["string", "null"]},
        "summary": {"type": "string"},
        "next_action": {"type": "string"},
    },
    "required": ["intent", "urgency", "customer_name", "phone", "email", "summary", "next_action"],
}

def extract(email_text: str) -> dict:
    msg = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=500,
        system="Extract customer request details. Use null for anything not stated. Never invent contact info.",
        tools=[{"name": "record_intake", "description": "Save the structured intake record.", "input_schema": SCHEMA}],
        tool_choice={"type": "tool", "name": "record_intake"},
        messages=[{"role": "user", "content": email_text}],
    )
    return msg.content[0].input

if __name__ == "__main__":
    sample = "hey its marcus, need my truck detailed before saturday if u can, its pretty bad lol. call me 803-555-0142"
    print(json.dumps(extract(sample), indent=2))

