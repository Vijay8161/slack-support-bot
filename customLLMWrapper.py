from langchain.llms.base import LLM
from typing import Optional, List
import requests


class CustomCloudLLM(LLM):
    url: str
    api_key: str
    model: str = "gemma-4-31B-it"

    def _call(self, prompt: str, stop: Optional[List[str]] = None) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }

        response = requests.post(
            self.url,
            json=payload,
            headers=headers,
            verify=False,
            timeout=30
        )

        result = response.json()

        return result.get("choices", [{}])[0].get("message", {}).get("content", "")

    @property
    def _llm_type(self) -> str:
        return "custom_cloud_llm"