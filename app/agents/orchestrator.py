from typing import Dict, Any, List
from collections import defaultdict

from app.agents.planner_agent import PlannerAgent
from app.agents.faq_agent import FaqAgent
from app.agents.order_agent import OrderAgent
from app.agents.response_agent import ResponseAgent

# In-memory session memory; in production you'd replace with Redis, DB, etc.
_session_memory: Dict[str, List[Dict[str, str]]] = defaultdict(list)

class Orchestrator:
    def __init__(self):
        self.planner = PlannerAgent()
        self.faq_agent = FaqAgent()
        self.order_agent = OrderAgent()
        self.response_agent = ResponseAgent()

    def get_history(self, session_id: str) -> List[Dict[str, str]]:
        return _session_memory[session_id]

    def append_history(self, session_id: str, role: str, content: str):
        _session_memory[session_id].append({"role": role, "content": content})

    def handle_user_query(self, session_id: str, user_message: str) -> Dict[str, Any]:
        # record user message
        self.append_history(session_id, "user", user_message)

        history = self.get_history(session_id)

        # 1) Get plan from planner agent
        plan = self.planner.plan(user_message, history)

        tool_results: List[Dict[str, Any]] = []

        # 2) Execute steps
        for step in plan:
            action = step.get("action")
            params = step.get("params", {})

            if action == "search_kb":
                query = params.get("query", user_message)
                res = self.faq_agent.run(query)
                tool_results.append(res)

            elif action == "check_order":
                order_id = params.get("order_id")
                if order_id:
                    res = self.order_agent.run(order_id)
                    tool_results.append(res)

            elif action == "answer":
                # final response handled later
                continue

        # 3) Generate final answer
        final_answer = self.response_agent.run(
            user_message=user_message,
            tool_results=tool_results,
            conversation_history=history,
        )

        # 4) Store final answer in history
        self.append_history(session_id, "assistant", final_answer)

        return {
            "answer": final_answer,
            "plan": plan,
            "tool_results": tool_results,
            "session_id": session_id,
        }

orchestrator = Orchestrator()
