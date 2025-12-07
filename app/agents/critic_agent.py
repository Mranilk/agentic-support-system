from typing import Dict, Any, List

from app.core.llm_client import generate_text

class CriticAgent:
    SYSTEM_PROMPT = """
You are a critical reviewer of customer support responses.

You receive:
- the user's message
- tool results (e.g. FAQ, order status)
- a draft assistant reply.

Your job:
- Check that the reply is factually consistent with the tools.
- Check tone (polite, professional).
- Check if it should be escalated to a human.

Output STRICT JSON with keys:
- "approved": boolean
- "reason": string
- "suggested_revision": string (empty if approved)
- "escalate": boolean
"""

    def review(
        self,
        user_message: str,
        tool_results: List[Dict[str, Any]],
        draft_reply: str,
    ) -> Dict[str, Any]:
        tools_str = ""
        for res in tool_results:
            tools_str += f"\n[Tool: {res.get('source','unknown')}]\n{res}\n"

        user_prompt = f"""
User message:
{user_message}

Tool results:
{tools_str}

Draft reply:
{draft_reply}

Review and respond in JSON.
"""

        raw = generate_text(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt,
            json_mode=True,
            temperature=0.2,
        )

        import json
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {
                "approved": True,
                "reason": "fallback parsing error",
                "suggested_revision": "",
                "escalate": False,
            }
