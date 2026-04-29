import anthropic
from ai.prompts import SYSTEM_PROMPT
from utils.logger import get_logger

log = get_logger(__name__)

class ClaudeClient:
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-6"):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self._system = [
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"}
            }
        ]

    def analyze(self, prompt: str, max_tokens: int = 1024) -> str:
        try:
            resp = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=self._system,
                messages=[{"role": "user", "content": prompt}],
            )
            return resp.content[0].text
        except Exception as e:
            log.error(f"Claude API error: {e}")
            return f"AI analysis unavailable: {e}"

    def chat(self, conversation: list, user_message: str) -> tuple[str, list]:
        conversation = list(conversation)
        conversation.append({"role": "user", "content": user_message})
        try:
            resp = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system=self._system,
                messages=conversation[-10:],
            )
            reply = resp.content[0].text
            conversation.append({"role": "assistant", "content": reply})
            return reply, conversation
        except Exception as e:
            log.error(f"Claude chat error: {e}")
            return f"AI chat unavailable: {e}", conversation[:-1]
