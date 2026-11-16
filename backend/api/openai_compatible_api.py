"""Any server that speaks the OpenAI chat format: OpenAI itself, Ollama, LM Studio, OpenRouter and others."""
import httpx

from models.assistant_models import AssistantUnavailable, Reply

SLOW = httpx.Timeout(600.0, connect=10.0)  # a model running on a home computer can take minutes


def _headers(api_key: str) -> dict:
    return {"Authorization": f"Bearer {api_key}"} if api_key else {}


def _plain(content) -> str:
    """Our messages carry text blocks; this format wants one string per message."""
    return content if isinstance(content, str) else "\n\n".join(block["text"] for block in content)


def ask_compatible(system: str, messages: list[dict], *, address: str, api_key: str, model: str) -> Reply:
    if not model:
        raise AssistantUnavailable("No model is chosen. Pick one in the AI assistant tab.")
    body = {"model": model, "messages": [{"role": "system", "content": system}] +
            [{"role": message["role"], "content": _plain(message["content"])} for message in messages]}
    data = _call("POST", address, "/chat/completions", api_key, body)
    try:
        choice = data["choices"][0]
        text = choice["message"]["content"] or ""
    except (KeyError, IndexError, TypeError) as error:
        raise AssistantUnavailable("The assistant's server sent a reply the app could not read.") from error
    if choice.get("finish_reason") == "length":
        raise AssistantUnavailable("The assistant's reply was cut off before it finished. Try a model with a larger limit.")
    if not text.strip():
        raise AssistantUnavailable("The assistant sent an empty reply.")
    return Reply(text=text, content=text, model=data.get("model") or model)


def list_models(address: str, api_key: str) -> list[str]:
    data = _call("GET", address, "/models", api_key, None, timeout=15.0)
    return sorted(item["id"] for item in data.get("data", []) if isinstance(item, dict) and item.get("id"))


def _call(method: str, address: str, path: str, api_key: str, body, timeout=SLOW) -> dict:
    if not address.startswith(("http://", "https://")):
        raise AssistantUnavailable("The server address must start with http:// or https://")
    try:
        response = httpx.request(method, address.rstrip("/") + path, headers=_headers(api_key), json=body, timeout=timeout)
    except httpx.TimeoutException as error:
        raise AssistantUnavailable("The assistant's server took too long to answer.") from error
    except httpx.HTTPError as error:
        raise AssistantUnavailable(f"Could not reach {address}. Check the address and that the server is running.") from error
    if response.status_code in (401, 403):
        raise AssistantUnavailable("The server rejected the API key.")
    if response.status_code == 404:
        raise AssistantUnavailable("The server does not know that model or address. Check both.")
    if response.status_code == 429:
        raise AssistantUnavailable("The server is rate-limiting this key, or the account is out of credit.")
    if response.status_code >= 400:
        raise AssistantUnavailable(f"The server answered with an error ({response.status_code}): {response.text[:200]}")
    try:
        return response.json()
    except ValueError as error:
        raise AssistantUnavailable("The server's answer was not in the expected format. Check the address ends in /v1.") from error
