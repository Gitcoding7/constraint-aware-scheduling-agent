# Constraint-Aware Multi-User Scheduling Agent

An LLM tool-calling scheduling assistant built with **FastAPI**, **OpenAI Function Calling**, and **SQLite**. Translates natural-language meeting requests into deterministic SQL interval constraint checks and conflict-free multi-user calendar bookings.

## Architecture Overview

```text
[Natural Language Request] ──> [LLM Scheduling Agent (Tool Calling)]
                                       │
                     ┌─────────────────┼─────────────────┐
                     ▼                 ▼                 ▼
          [check_availability]  [create_booking]  [list_bookings]
                     │                 │                 │
                     └─────────────────┼─────────────────┘
                                       ▼
                         [SQLite Relational Engine]
                         (Interval Overlap Constraints)
```

## Key Features
- **Natural-Language to SQL Constraint Execution:** Converts free-form scheduling prompts into structured tool calls (`check_availability`, `create_booking`, `list_bookings`).
- **Deterministic Conflict Resolution:** Enforces SQL interval overlap checks across multi-user participant lists before committing any booking.
- **Full Tool Execution Trace:** Returns step-by-step tool invocation logs alongside conversational responses for observability.

## Quickstart

```bash
# 1. Clone the repository
git clone [https://github.com/Gitcoding7/constraint-aware-scheduling-agent.git](https://github.com/Gitcoding7/constraint-aware-scheduling-agent.git)
cd constraint-aware-scheduling-agent

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment variables
cp .env.example .env

# 4. Start the FastAPI server
uvicorn scheduler.main:app --reload
```

## API Endpoints
- `POST /schedule` — Processes a natural-language scheduling request (`request`) via the tool-calling loop.
- `GET /bookings` — Lists all active bookings stored in the SQLite database.
