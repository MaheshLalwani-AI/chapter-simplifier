import json
import os
from typing import Type

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel
from app.services.cache import (
    generate_cache_key,
    load_from_cache,
    save_to_cache,
)

load_dotenv()


class LLMClient:
    """
    Provider-agnostic LLM client.
    """

    def __init__(self):
        self.client = OpenAI(
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url="https://openrouter.ai/api/v1",
        )

        self.model = os.getenv(
            "LLM_MODEL",
            "deepseek/deepseek-chat-v3-0324",
        )

    def generate(
    self,
    prompt: str,
    temperature: float = 0.2,) -> str:
        """
        Standard text generation with caching.
        """

        cache_key = generate_cache_key(
            f"{self.model}:{prompt}:{temperature}"
        )

        cached_response = load_from_cache(
            cache_key
        )

        if cached_response:

            return cached_response["response"]

        
        response = self.client.chat.completions.create(
            model=self.model,
            temperature=temperature,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
        )
        if os.getenv("DEBUG_LLM_RESPONSE") == "1":
            print("\nRAW MODEL RESPONSE:\n")
            print(response)

        content = (
            response.choices[0]
            .message.content
        )

        save_to_cache(
            cache_key,
            {
                "response": content,
            },
        )

        return content

    def generate_structured(
    self,
    prompt: str,
    response_model: Type[BaseModel],
    temperature: float = 0.2,
):
        """
        Structured schema-constrained generation.
        """

        schema_json = json.dumps(
            response_model.model_json_schema(),
            indent=2,
        )

        enhanced_prompt = f"""
    You are a structured JSON extraction engine.

    Return ONLY valid JSON.

    DO NOT:
    - explain anything
    - add markdown
    - use triple backticks
    - add comments

    The JSON MUST follow this schema exactly:

    {schema_json}

    User Request:
    {prompt}
    """

        response = self.client.chat.completions.create(
            model=self.model,
            temperature=temperature,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a strict JSON generator."
                    ),
                },
                {
                    "role": "user",
                    "content": enhanced_prompt,
                },
            ],
        )

        content = response.choices[0].message.content

        parsed_json = json.loads(content)

        validated_output = response_model.model_validate(
            parsed_json
        )

        return validated_output
