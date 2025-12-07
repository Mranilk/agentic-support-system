import json
from typing import Any, Dict, List

import google.generativeai as genai

from app.core.config import settings

genai.configure(api_key=settings.GEMINI_API_KEY)

def generate_text(
    system_prompt: str,
    user_prompt: str,
    json_mode: bool = False,
    temperature: float = 0.3,
) -> str:
    """
    Calls Gemini with an optional 'JSON-only' style prompt.
    """
    model = genai.GenerativeModel(
        model_name=settings.GEMINI_MODEL_NAME,
        system_instruction=system_prompt,
    )

    response = model.generate_content(
        user_prompt,
        generation_config={
            "temperature": temperature,
        },
    )

    text = response.text

    if json_mode:
        # try to extract JSON safely
        try:
            # Gemini might wrap JSON in ```json ... ```
            cleaned = text.strip().strip("```").replace("json", "", 1).strip()
            return cleaned
        except Exception:
            return text

    return text
