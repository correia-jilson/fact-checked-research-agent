"""The only file that talks to the LLM provider.

Agents call `chat()` or `ask_json()` and never import a provider's library
themselves, so switching providers means changing this file alone.

DeepSeek accepts the same request format as OpenAI, which is why we use the
`openai` library and only change the address it talks to.
"""

import json
import os
from typing import TypeVar

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, ValidationError

BASE_URL = "https://api.deepseek.com"
MODEL = "deepseek-flash"
MAX_JSON_ATTEMPTS = 3

Schema = TypeVar("Schema", bound=BaseModel)


def chat(messages: list, tools: list | None = None, json_mode: bool = False):
    """Send the conversation so far and return the model's next message.

    The model remembers nothing between calls, so we send every message each time.
    """
    load_dotenv()  # Reads your keys from the .env file.
    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        raise RuntimeError("LLM_API_KEY is missing. Add it to your .env file.")

    request = {"model": MODEL, "messages": messages}
    if tools:
        request["tools"] = tools
    if json_mode:
        request["response_format"] = {"type": "json_object"}

    client = OpenAI(api_key=api_key, base_url=BASE_URL)
    response = client.chat.completions.create(
        **request,
        # Thinking mode is slower and uses more tokens. We don't need it yet.
        extra_body={"thinking": {"type": "disabled"}},
    )
    return response.choices[0].message


def ask_json(prompt: str, schema: type[Schema]) -> Schema:
    """Ask a question and get the answer as a checked Python object.

    JSON mode makes the model reply in JSON, but not always with the fields we
    asked for. So Pydantic checks the reply, and if it is wrong we send the
    error back and let the model try again.
    """
    messages = [
        {
            "role": "system",
            "content": "Reply with only a JSON object that matches this JSON schema:\n"
            + json.dumps(schema.model_json_schema()),
        },
        {"role": "user", "content": prompt},
    ]
    for _ in range(MAX_JSON_ATTEMPTS):
        reply = chat(messages, json_mode=True).content or ""
        try:
            return schema.model_validate_json(reply)
        except ValidationError as error:
            messages.append(
                {
                    "role": "user",
                    "content": f"Your last reply was not valid:\n{error}\n"
                    "Send the corrected JSON object.",
                }
            )
    raise RuntimeError(f"No valid {schema.__name__} after {MAX_JSON_ATTEMPTS} tries.")
