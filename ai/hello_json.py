from typing import Literal

from ollama import chat
from pydantic import BaseModel


class Answer(BaseModel):
    result: Literal["W", "D", "L", "U"]


prompt = """Decide the result for Manchester United.
Answer W if United won, D if it was a draw, L if United lost, U if unclear.
Headline: Fernandes penalty sinks Spurs as United climb to fifth"""

response = chat(
    model="llama3.2:3b",
    messages=[{"role": "user", "content": prompt}],
    format=Answer.model_json_schema(),
    options={"temperature": 0},
)
print(response.message.content)
print(Answer.model_validate_json(response.message.content).result)
