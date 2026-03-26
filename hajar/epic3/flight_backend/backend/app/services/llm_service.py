import anthropic
from app.core.config import settings


class LLMService:
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    def generate_hql(self, schema: str, user_query: str, error_context: str = None) -> str:
        base_prompt = f"""You are a senior data engineer. Convert the user question into SQL for SQLite database.

[Table Schema]
{schema}

[User Question]
{user_query}

[Requirements]
1. Only use columns provided in the schema.
2. Output ONLY raw SQL. No markdown, no explanation.
3. Always add LIMIT 100 unless user asks for all data.
4. Use standard SQLite syntax only.
5. For airline queries use airline_name column directly."""

        if error_context:
            base_prompt += f"""

[Previous Attempt Failed]
{error_context}

Please fix the SQL and output only the corrected query."""

        message = self.client.messages.create(
            model="claude-opus-4-5",
            max_tokens=512,
            messages=[{"role": "user", "content": base_prompt}]
        )

        hql = message.content[0].text.strip()
        if hql.startswith("```"):
            hql = "\n".join(hql.split("\n")[1:-1])
        return hql
