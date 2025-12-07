from typing import List, Dict, Any, Optional

from app.core.llm_client import generate_text
from app.agents.critic_agent import CriticAgent

class ResponseAgent:
    SYSTEM_PROMPT = """
You are a senior customer support agent.
Respond clearly, politely, and concisely.
Use ONLY the information from the tools and history.
If critical details are missing, say you'll escalate to a human.
"""

    def __init__(self, use_critic: bool = True):
        self.use_critic = use_critic
        self.critic = CriticAgent() if use_critic else None

    def _draft(
        self,
        user_message: str,
        tool_results: List[Dict[str, Any]],
        conversation_history: List[Dict[str, str]],
    ) -> str:
        history_str = "\n".join(
            f"{turn['role'].upper()}: {turn['content']}" for turn in conversation_history[-10:]
        )

        tools_str = ""
        for res in tool_results:
            tools_str += f"\n[Tool: {res.get('source', 'unknown')}]\n{res}\n"

        user_prompt = f"""
Conversation history:
{history_str}

User message:
{user_message}

Tool results:
{tools_str}

Write the final answer to the user.
"""

        return generate_text(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt,
            json_mode=False,
            temperature=0.3,
        )

    def run(
        self,
        user_message: str,
        tool_results: List[Dict[str, Any]],
        conversation_history: List[Dict[str, str]],
    ) -> Dict[str, Any]:
        draft = self._draft(user_message, tool_results, conversation_history)

        if not self.use_critic:
            return {"final": draft, "draft": draft, "review": None}

        review = self.critic.review(user_message, tool_results, draft)

        if review.get("approved", True) and not review.get("escalate", False):
            final = draft
        else:
            suggested = review.get("suggested_revision") or draft
            final = suggested

        return {"final": final, "draft": draft, "review": review}
