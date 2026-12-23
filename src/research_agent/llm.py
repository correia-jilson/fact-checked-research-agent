"""The only file that talks to the LLM provider.

Agents call `chat()` and never import a provider's library themselves, so
switching providers means changing this file alone.

DeepSeek accepts the same request format as OpenAI, which is why we use the
`openai` library and only change the address it talks to.
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

BASE_URL = "https://api.deepseek.com"
MODEL = "deepseek-flash"


def chat(messages: list, tools: list | None = None):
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

    client = OpenAI(api_key=api_key, base_url=BASE_URL)
    response = client.chat.completions.create(
        **request,
        # Thinking mode is slower and uses more tokens. We don't need it yet.
        extra_body={"thinking": {"type": "disabled"}},
    )
    return response.choices[0].message
