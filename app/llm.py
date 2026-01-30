import os
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()


class LLMUnavailable(Exception):
    """Raised when LLM cannot be reached after retries."""


class LLMClient:
    def __init__(
        self,
        *,
        model: str = "gpt-4o-mini",
        temperature: float = 0.0,
        timeout: int = 30,
        max_retries: int = 1,
    ):
        self.model = model
        self.temperature = temperature
        self.timeout = timeout
        self.max_retries = max_retries
        self._client = None  # lazy-initialized

    def _get_client(self):
        """
        Lazily create OpenAI client.
        This avoids importing openai during test collection.
        """
        if self._client is None:
            try:
                from openai import OpenAI
            except ImportError as e:
                raise LLMUnavailable("OpenAI SDK not installed") from e

            self._client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        return self._client

    def chat(self, messages: List[Dict]) -> str:
        """
        Generic chat completion wrapper.
        No prompts, no business logic.
        """
        attempts = 0

        while attempts <= self.max_retries:
            try:
                client = self._get_client()

                response = client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                    timeout=self.timeout,
                )

                return response.choices[0].message.content.strip()

            except Exception:
                attempts += 1

        raise LLMUnavailable("LLM quota exhausted or timed out")
