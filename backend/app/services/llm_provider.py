
import httpx

from backend.app.core.config import settings


class LLMProviderError(Exception):
    """Raised when an LLM provider request fails."""


class LLMProvider:

    def __init__(self):
        self.provider = settings.LLM_PROVIDER.lower().strip()
        self.timeout = 60.0

    def is_configured(self) -> bool:
        if self.provider == "groq":
            return bool(
                settings.GROQ_API_KEY.strip()
                and settings.GROQ_MODEL.strip()
            )

        if self.provider == "ollama":
            return bool(settings.OLLAMA_MODEL.strip())

        return False

    def generate(
        self,
        prompt: str,
        system_prompt: str = (
            "You are OpsSage AI, an IT incident investigation assistant. "
            "Provide evidence-based, cautious and explainable responses."
        ),
    ) -> str:

        if not self.is_configured():
            raise LLMProviderError(
                f"LLM provider '{self.provider}' is not configured."
            )

        try:
            if self.provider == "groq":
                return self._generate_groq(prompt, system_prompt)

            if self.provider == "ollama":
                return self._generate_ollama(prompt, system_prompt)

            raise LLMProviderError(
                f"Unsupported LLM provider: {self.provider}"
            )

        except httpx.TimeoutException as exc:
            raise LLMProviderError(
                "LLM request timed out."
            ) from exc

        except httpx.HTTPStatusError as exc:
            raise LLMProviderError(
                f"LLM API returned HTTP {exc.response.status_code}."
            ) from exc

        except httpx.RequestError as exc:
            raise LLMProviderError(
                f"Unable to connect to {self.provider}."
            ) from exc

        except (KeyError, ValueError) as exc:
            raise LLMProviderError(
                "LLM provider returned an unexpected response."
            ) from exc

    def _generate_groq(
        self,
        prompt: str,
        system_prompt: str,
    ) -> str:

        url = "https://api.groq.com/openai/v1/chat/completions"

        headers = {
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": settings.GROQ_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
        }

        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                url,
                headers=headers,
                json=payload,
            )

            response.raise_for_status()
            data = response.json()

        return data["choices"][0]["message"]["content"].strip()

    def _generate_ollama(
        self,
        prompt: str,
        system_prompt: str,
    ) -> str:

        url = (
            f"{settings.OLLAMA_BASE_URL.rstrip('/')}/api/chat"
        )

        payload = {
            "model": settings.OLLAMA_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            "stream": False,
        }

        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                url,
                json=payload,
            )

            response.raise_for_status()
            data = response.json()

        return data["message"]["content"].strip()
