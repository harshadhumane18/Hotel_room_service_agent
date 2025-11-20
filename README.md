# Hotel Room Service Agent
 
Conversational hotel room-service assistant powered by LangGraph, Gemini, and MongoDB. The agent understands natural-language guest requests, checks menu availability, validates dietary constraints, and records confirmed orders—all through a rich CLI experience.
 
---
 
## Features
 
- Conversational ordering with clarification, recommendation, and order-confirmation loops.
- MongoDB-backed menu, inventory, guest profiles, conversation history, and order tracking.
- Automated menu search, stock checks, time-window validation, and dietary preference screening.
- Gemini (`gemini-pro`) LLM orchestrated via LangGraph nodes and custom agent tools.
- Rich CLI with built-in commands for menu lookup, order history, and contextual prompts.
- Seed script for deterministic demo data plus sample conversations in `examples/`.
 
---
 
## Tech Stack
 
- Python 3.10+
- LangChain + LangGraph
- Google Generative AI (Gemini) via `langchain-google-genai`
- MongoDB (self-hosted Atlas or local)
- `rich` for terminal UX
- `python-dotenv` for configuration
 
---
 
## Prerequisites
 
1. **Python** ≥ 3.10 (`python3 --version`)
2. **MongoDB** connection string (local or Atlas cluster) with create/update permissions.
3. **Google AI Studio API key** with Gemini access (`gemini-pro` model).
4. (Optional) `make`, `pyenv`, or other tooling if you prefer, but not required.
 
---
 
## Setup
 
git clone <repo-url> hotel-room-service-agent
cd hotel-room-service-agent
 
# Create & activate a virtual environment (choose one style)
python3 -m venv .venv
source .venv/bin/activate
 
# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt---
 
## Environment Variables
 
Create a `.env` file in the project root (same level as `main.py`) with:
 
| Variable        | Required | Example / Notes                                  |
|-----------------|----------|--------------------------------------------------|
| `GEMINI_API_KEY`| ✅       | Google AI Studio key with access to `gemini-pro` |
| `MONGODB_URI`   | ✅       | `mongodb+srv://user:pass@cluster.mongodb.net/db` |
| `DATABASE_NAME` | optional | Defaults to `hotel_room_service`                 |
| `LOG_LEVEL`     | optional | `DEBUG`, `INFO` (default), `WARNING`, etc.       |
 
> The app auto-loads `.env` via `python-dotenv`. Never commit real keys.
 
---
 
## Seed the Database (demo data)
 
Populate menu items, inventory, and sample guests:
 
# Make sure the venv is active and .env is configured
python data/seed_data.pyYou should see ✓ logs confirming inserts. Run it again anytime to reset demo data.
 
---
 
## Run the Agent
 
python main.py1. Enter a guest ID (default: `GUEST001`) and name.
2. Use natural language (e.g., “I’d like a vegetarian breakfast and orange juice”).
3. Built-in commands:
   - `menu` – list available menu items
   - `orders` – show last 10 orders for the guest
   - `help` – command summary
   - `clear` – refresh the terminal
   - `exit` – quit gracefully
 
Conversation transcripts, order drafts, and final orders are persisted per guest/session.
 
---
 
## Logs
 
- Console output uses `rich` for readability.
- File logs live in `logs/hotel_agent_<YYYYMMDD>.log`. Adjust `LOG_LEVEL` in `.env` if needed.
 
---


## Conversation Examples

See `examples/conversation_examples.md` for sample conversations.

---
