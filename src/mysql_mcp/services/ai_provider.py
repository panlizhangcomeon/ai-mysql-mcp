import logging
from openai import AsyncOpenAI

logger = logging.getLogger(__name__)


class AIProvider:
    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1",
                 model: str = "gpt-4o", temperature: float = 0.0):
        self.client = AsyncOpenAI(api_key=api_key, base_url=base_url)
        self.model = model
        self.temperature = temperature

    async def chat(self, system_prompt: str, user_prompt: str, max_tokens: int = 2048) -> str:
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=self.temperature,
                max_tokens=max_tokens,
            )
            content = response.choices[0].message.content
            logger.debug(f"AI 响应: {content[:200]}...")
            return content
        except Exception as e:
            logger.error(f"OpenAI API 调用失败: {e}")
            raise
