"""Shared helpers: ask the local model, and save every answer."""

import os

from dotenv import load_dotenv
from ollama import chat
from pydantic import ValidationError
from sqlalchemy import create_engine, text

load_dotenv()
MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
engine = create_engine(
    "postgresql+psycopg://"
)  # connection details come from PG* variables


def ask(prompt, schema):
    """Send one prompt. Return the raw text and the parsed answer (None if invalid)."""
    response = chat(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        format=schema.model_json_schema(),  # force JSON in this shape
        options={"temperature": 0},  # same input, same output
    )
    raw = response.message.content
    try:
        return raw, schema.model_validate_json(raw)
    except ValidationError:
        # Keep the run going: the caller saves the raw reply with no answer,
        # so the audit trail shows it and a rerun does not retry it forever.
        print(f"invalid reply, saved without an answer: {raw[:80]!r}")
        return raw, None


def already_done(task, prompt_version):
    sql = text("""select article_id from ai.llm_outputs
                  where task = :t and model = :m and prompt_version = :v""")
    with engine.connect() as conn:
        rows = conn.execute(sql, {"t": task, "m": MODEL, "v": prompt_version})
        return {r.article_id for r in rows}


def save(article_id, task, prompt_version, prompt, raw, label=None, score=None):
    sql = text("""insert into ai.llm_outputs
                  (article_id, task, model, prompt_version, prompt, raw_output, label, score)
                  values (:a, :t, :m, :v, :p, :r, :l, :s)""")
    with engine.begin() as conn:
        conn.execute(
            sql,
            {
                "a": article_id,
                "t": task,
                "m": MODEL,
                "v": prompt_version,
                "p": prompt,
                "r": raw,
                "l": label,
                "s": score,
            },
        )
