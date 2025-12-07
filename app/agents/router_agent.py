from typing import Dict, Any, List

from app.core.llm_client import generate_text

class RouterAgent:
    SYSTEM_PROMPT = """
You are a routing agent for a customer support system.

You must classify:
- intent: one of ["faq", "order", "billing", "chitchat", "other"]
- risk_level: one of ["low", "medium", "high"]

FAQ: questions about policies, product features, how-to.
Order: questions about delivery, shipping, specific order IDs.
Billing: charges, refunds, invoices, payment methods.
Chitchat: greetings, small talk.
Other: anything not covered above (e.g. legal, medical, highly sensitive topics).

Output STRICT JSON with keys: "intent", "risk_level".
NO extra text.
"""

    def route(self, user_message: str, history: List[Dict[str, str]]) -> Dict[str, Any]:
        history_str = "\n".join(
            f"{turn['role'].upper()}: {turn['content']}" for turn in history[-5:]
        )

        user_prompt = f"""
Conversation history:
{history_str}

User message:
{user_message}

Classify intent and risk_level.
"""

        raw = generate_text(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt,
            json_mode=True,
            temperature=0.1,
        )

        # best-effort JSON parse
        import json
        try:
            data = json.loads(raw)
            intent = data.get("intent", "other")
            risk = data.get("risk_level", "medium")
        except json.JSONDecodeError:
            intent = "other"
            risk = "medium"

        return {"intent": intent, "risk_level": risk}
