"""Ask Grok a floor-plan question in plain English.

Grok does not do the arithmetic itself. It is given the calculator functions
in tools.py as function-calling tools (Grok Responses API), decides which to
call, and this script runs them locally and sends the results back.

    export XAI_API_KEY=...
    python ask_grok.py "A bedroom is 14 ft by 12 ft 6 in on the centerlines. What is its real size?"

Standard library only.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from tools import TOOLS, call_tool

DEFAULT_BASE_URL = "https://api.grok.com/v1"
DEFAULT_MODEL = "grok-4.7"
INSTRUCTIONS = (
    "You answer questions about floor-plan dimensions. Never do wall-thickness or area arithmetic yourself: "
    "call the provided tools and report their numbers exactly. If a needed dimension is missing, ask for it."
)


class GrokError(RuntimeError):
    pass


def _post(url: str, api_key: str, body: dict, timeout: float) -> dict:
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as problem:
        detail = problem.read().decode("utf-8", "replace")[:300]
        raise GrokError(f"Grok API answered {problem.code}: {detail}") from None
    except urllib.error.URLError as problem:
        raise GrokError(f"could not reach the Grok API: {problem.reason}") from None


def ask(
    question: str,
    api_key: str | None = None,
    model: str | None = None,
    base_url: str | None = None,
    max_rounds: int = 6,
    timeout: float = 120.0,
    log: list | None = None,
) -> str:
    """Return Grok's answer. Each tool call made on the way is appended to log."""
    api_key = (api_key or os.environ.get("XAI_API_KEY") or "").strip()  # a pasted key often carries a stray space or newline
    if not api_key:
        raise GrokError("set the XAI_API_KEY environment variable")
    url = (base_url or os.environ.get("GROK_API_BASE") or DEFAULT_BASE_URL).rstrip("/") + "/responses"
    model = model or os.environ.get("GROK_MODEL") or DEFAULT_MODEL
    tools = [{"type": "function", **tool} for tool in TOOLS]

    body = {
        "model": model,
        "input": [{"role": "system", "content": INSTRUCTIONS}, {"role": "user", "content": question}],
        "tools": tools,
        "tool_choice": "auto",
    }
    for _ in range(max_rounds):
        response = _post(url, api_key, body, timeout)
        output = response.get("output", [])
        calls = [item for item in output if item.get("type") == "function_call"]
        if not calls:
            texts = [
                part.get("text", "")
                for item in output
                if item.get("type") == "message"
                for part in item.get("content", [])
                if part.get("text")
            ]
            if not texts:
                raise GrokError("the response held neither a tool call nor any text")
            return "\n".join(texts)

        results = []
        for call in calls:
            try:
                arguments = json.loads(call.get("arguments") or "{}")
            except ValueError:
                arguments, result = {}, {"error": "arguments were not valid JSON"}
            else:
                result = call_tool(call.get("name", ""), arguments)
            if log is not None:
                log.append({"tool": call.get("name"), "arguments": arguments, "result": result})
            results.append({"type": "function_call_output", "call_id": call.get("call_id"), "output": json.dumps(result)})
        body = {"model": model, "input": results, "tools": tools, "previous_response_id": response.get("id")}
    raise GrokError(f"no final answer after {max_rounds} rounds of tool calls")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Ask Grok a floor-plan question; it uses the local calculator as tools.")
    parser.add_argument("question")
    parser.add_argument("--model", default=None, help=f"default {DEFAULT_MODEL}, or $GROK_MODEL")
    parser.add_argument("--show-tools", action="store_true", help="print each tool call Grok made")
    args = parser.parse_args()
    calls: list = []
    try:
        answer = ask(args.question, model=args.model, log=calls)
    except GrokError as problem:
        raise SystemExit(f"error: {problem}")
    if args.show_tools:
        for entry in calls:
            print(f"[tool] {entry['tool']}({json.dumps(entry['arguments'])}) -> {json.dumps(entry['result'])}")
    print(answer)
