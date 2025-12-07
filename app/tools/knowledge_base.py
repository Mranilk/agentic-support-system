import json
import os
from typing import List, Tuple

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from app.core.config import settings

class KnowledgeBase:
    def __init__(self, faqs_path: str = "data/faqs.json"):
        self.faqs_path = faqs_path
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL_NAME)
        self.questions, self.answers = self._load_faqs()
        self.index = self._build_index()

    def _load_faqs(self) -> Tuple[List[str], List[str]]:
        if not os.path.exists(self.faqs_path):
            raise FileNotFoundError(f"FAQs file not found at {self.faqs_path}")

        with open(self.faqs_path, "r") as f:
            faqs = json.load(f)

        questions = [item["question"] for item in faqs]
        answers = [item["answer"] for item in faqs]
        return questions, answers

    def _build_index(self):
        embeddings = self.model.encode(self.questions)
        dim = embeddings.shape[1]
        index = faiss.IndexFlatL2(dim)
        index.add(np.array(embeddings, dtype=np.float32))
        return index

    def search(self, query: str, k: int = 3) -> List[dict]:
        query_emb = self.model.encode([query])
        distances, indices = self.index.search(
            np.array(query_emb, dtype=np.float32), k
        )

        results = []
        for idx in indices[0]:
            q = self.questions[idx]
            a = self.answers[idx]
            results.append({"question": q, "answer": a})
        return results

knowledge_base = KnowledgeBase()
