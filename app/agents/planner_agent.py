import json
import re
from typing import List, Dict, Any

from app.core.llm_client import generate_text

class PlannerAgent:
    """
    Uses Gemini to create a structured plan (actions) for how to handle a user message.

    Actions supported:
    - "search_kb"  : use FAQ / docs
    - "check_order": call CRM tool
    - "answer"     : call response agent to answer user
    """

    SYSTEM_PROMPT = """
You are a planning agent in a multi-agent customer support system.

You must output a JSON array of steps. Each step is an object with:
- "action": one of ["search_kb", "check_order", "answer"]
- "params": a JSON object with any parameters needed.

Guidelines:
- If the user asks about policies, features, or how-to, use "search_kb".
- If the user mentions an order ID like ORD123, use "check_order".
- Always end the plan with an "answer" action.

Only output valid JSON. No extra text.
"""

    def extract_order_id(self, text: str) -> str | None:
        match = re.search(r"ORD\d+", text.upper())
        return match.group(0) if match else None

    def plan(self, user_message: str, conversation_history: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        history_str = "\n".join(
            [f"{turn['role'].upper()}: {turn['content']}" for turn in conversation_history]
        )

        user_prompt = f"""
Conversation so far:
{history_str}

New user message:
{user_message}

Decide what steps to take.
Remember: output ONLY JSON.
"""

        raw_json = generate_text(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt,
            json_mode=True,
            temperature=0.1,
        )

        try:
            plan = json.loads(raw_json)
        except json.JSONDecodeError:
            # basic fallback
            order_id = self.extract_order_id(user_message) or ""
            plan = [
                {"action": "search_kb", "params": {"query": user_message}},
            ]
            if order_id:
                plan.append({"action": "check_order", "params": {"order_id": order_id}})
            plan.append({"action": "answer", "params": {}})

        return plan
