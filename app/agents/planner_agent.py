import uuid
from typing import Dict, Any, List

from app.agents.router_agent import RouterAgent
from app.agents.planner_agent import PlannerAgent
from app.agents.faq_agent import FaqAgent
from app.agents.order_agent import OrderAgent
from app.agents.response_agent import ResponseAgent
from app.storage.conversation_store import conversation_store
from app.core.logging_utils import setup_logger

logger = setup_logger(__name__)

class Orchestrator:
    def __init__(self):
        self.router = RouterAgent()
        self.planner = PlannerAgent()
        self.faq_agent = FaqAgent()
        self.order_agent = OrderAgent()
        self.response_agent = ResponseAgent(use_critic=True)

    def _generate_request_id(self) -> str:
        return str(uuid.uuid4())

    def handle_user_query(self, session_id: str, user_message: str) -> Dict[str, Any]:
        request_id = self._generate_request_id()
        logger.info(f"[{request_id}] New message in session {session_id}: {user_message!r}")

        # Load history from persistent store
        history = conversation_store.get_history(session_id)

        # 1) Route
        router_result = self.router.route(user_message, history)
        logger.info(f"[{request_id}] Router result: {router_result}")

        # Log user turn
        conversation_store.add_turn(
            session_id=session_id,
            request_id=request_id,
            role="user",
            content=user_message,
            router_result=router_result,
        )

        # 2) Plan
        plan = self.planner.plan(user_message, history)
        logger.info(f"[{request_id}] Plan: {plan}")

        tool_results: List[Dict[str, Any]] = []

        # 3) Execute tools according to plan
        for step in plan:
            action = step.get("action")
            params = step.get("params", {})
            logger.info(f"[{request_id}] Executing step: {action} {params}")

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
                # handled after loop
                continue

        # 4) Generate response (with critic)
        response_info = self.response_agent.run(
            user_message=user_message,
            tool_results=tool_results,
            conversation_history=history,
        )

        final_answer = response_info["final"]
        review = response_info["review"]

        flags = {
            "router_intent": router_result.get("intent"),
            "router_risk": router_result.get("risk_level"),
            "escalate": bool(review and review.get("escalate")),
        }

        # 5) Persist assistant turn
        conversation_store.add_turn(
            session_id=session_id,
            request_id=request_id,
            role="assistant",
            content=final_answer,
            router_result=router_result,
            plan=plan,
            tool_results=tool_results,
            flags=flags,
        )

        logger.info(f"[{request_id}] Final answer (escalate={flags['escalate']}): {final_answer!r}")

        return {
            "answer": final_answer,
            "session_id": session_id,
            "request_id": request_id,
            "router": router_result,
            "plan": plan,
            "tool_results": tool_results,
            "review": review,
            "flags": flags,
        }

orchestrator = Orchestrator()
