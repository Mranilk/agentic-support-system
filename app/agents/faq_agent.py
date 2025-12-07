from typing import Dict, Any, List

from app.tools.knowledge_base import knowledge_base

class FaqAgent:
    """
    Uses the knowledge base to fetch relevant FAQ entries.
    """

    def run(self, query: str) -> Dict[str, Any]:
        results = knowledge_base.search(query, k=3)
        return {
            "source": "faq_agent",
            "query": query,
            "results": results,
        }
