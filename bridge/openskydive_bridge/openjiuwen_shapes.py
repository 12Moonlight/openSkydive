"""Reads the shapes openJiuwen hands back: tool arguments and invoke results."""

import json
from typing import Any

PLAIN_ANSWER = "Done"
PLAIN_FAILURE = "The agent could not finish"


class AgentFailed(RuntimeError):
    """The agent returned an error instead of an answer."""


def call_arguments(arguments: Any) -> tuple[str, str]:
    """The (title, code) of a computer_use call, whatever form its arguments took."""
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments)
        except ValueError:
            return "", ""
    if not isinstance(arguments, dict):
        return "", ""
    title, code = arguments.get("title"), arguments.get("code")
    return (title if isinstance(title, str) else "", code if isinstance(code, str) else "")


def answer_text(result: Any) -> str:
    """The final answer of an invoke result; an error result raises AgentFailed."""
    if isinstance(result, dict):
        output = result.get("output")
        text = output.strip() if isinstance(output, str) else ""
        if result.get("result_type") == "error":
            raise AgentFailed(text or PLAIN_FAILURE)
        return text or PLAIN_ANSWER
    return (result.strip() if isinstance(result, str) else "") or PLAIN_ANSWER
