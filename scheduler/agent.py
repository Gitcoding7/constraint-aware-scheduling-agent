import json
import os
from typing import Any, Dict, List
from openai import OpenAI
from scheduler.db import check_availability, create_booking, list_bookings

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "check_availability",
            "description": "Checks whether all participants are free during the requested ISO time window.",
            "parameters": {
                "type": "object",
                "properties": {
                    "participants": {"type": "array", "items": {"type": "string"}},
                    "start_time": {"type": "string", "description": "ISO-8601 timestamp e.g. 2026-12-01T10:00:00"},
                    "end_time": {"type": "string", "description": "ISO-8601 timestamp e.g. 2026-12-01T11:00:00"},
                },
                "required": ["participants", "start_time", "end_time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "create_booking",
            "description": "Books a conflict-free meeting after verifying participant availability.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "participants": {"type": "array", "items": {"type": "string"}},
                    "start_time": {"type": "string"},
                    "end_time": {"type": "string"},
                },
                "required": ["title", "participants", "start_time", "end_time"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_bookings",
            "description": "Lists all scheduled meetings in the relational database.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
]

TOOL_DISPATCH = {
    "check_availability": lambda args: check_availability(**args),
    "create_booking": lambda args: create_booking(**args),
    "list_bookings": lambda args: list_bookings(),
}


def run_scheduling_agent(user_request: str) -> Dict[str, Any]:
    messages: List[Dict[str, Any]] = [
        {
            "role": "system",
            "content": (
                "You are a constraint-aware multi-user scheduling agent. "
                "Always check participant availability before booking a meeting. "
                "If a time conflict exists, report the exact conflicting participants and times."
            ),
        },
        {"role": "user", "content": user_request},
    ]

    executed_tools = []
    for _ in range(5):
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0,
        )
        msg = response.choices[0].message
        messages.append(msg.model_dump(exclude_none=True))

        if not msg.tool_calls:
            return {"reply": msg.content, "tool_trace": executed_tools}

        for tool_call in msg.tool_calls:
            fn_name = tool_call.function.name
            fn_args = json.loads(tool_call.function.arguments or "{}")
            result = TOOL_DISPATCH[fn_name](fn_args)
            executed_tools.append({"tool": fn_name, "args": fn_args, "result": result})
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result),
                }
            )

    return {"reply": "Unable to complete scheduling within step budget.", "tool_trace": executed_tools}
