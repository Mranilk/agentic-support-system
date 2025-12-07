from typing import List, Dict, Any

from app.core.llm_client import generate_text

class ResponseAgent:
    SYSTEM_PROMPT = """
You are a senior customer support agent.
You receive:
- the user's latest message
- a list of tool results (FAQ search, order info, etc.)
- recent conversation history.

Your job:
- Write a friendly, concise, accurate reply.
- Base your response ONLY on the provided tool results and history.
- If something is unknown, say you'll escalate to a human.
"""

    def run(
        self,
        user_message: str,
        tool_results: List[Dict[str, Any]],
        conversation_history: List[Dict[str, str]],
    ) -> str:
        history_str = "\n".join(
            [f"{turn['role'].upper()}: {turn['content']}" for turn in conversation_history]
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

        answer = generate_text(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt,
            json_mode=False,
            temperature=0.3,
        )
        return answer
