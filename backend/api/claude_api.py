"""Everything about Anthropic's Claude API. The key comes from the AI assistant tab, or from the .env file."""
import anthropic

from config.settings import get_settings
from models.assistant_models import AssistantUnavailable, Reply

# Models that can hand a declined request to another model on the server.
WITH_FALLBACK = ("claude-fable-5", "claude-opus-5", "claude-sonnet-5-5")


ClaudeUnavailable = AssistantUnavailable  # the name older code and tests use


def ask_claude(system: str, messages: list[dict], *, api_key: str = "", model: str = "") -> Reply:
    settings = get_settings()
    api_key, model = api_key or settings.anthropic_api_key, model or settings.letter_model
    if not api_key:
        raise ClaudeUnavailable("No Claude API key is set. Add one in the AI assistant tab.")
    client = anthropic.Anthropic(api_key=api_key)
    extra = {}
    if model.startswith(WITH_FALLBACK):
        extra = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}
    try:
        response = client.beta.messages.create(
            model=model, max_tokens=16000, system=system, messages=messages,
            output_config={"effort": "high"}, **extra,
        )
    except anthropic.AuthenticationError as error:
        raise ClaudeUnavailable("Claude rejected the API key. Check it in the AI assistant tab.") from error
    except anthropic.PermissionDeniedError as error:
        raise ClaudeUnavailable("The API key is not allowed to use this model.") from error
    except anthropic.NotFoundError as error:
        raise ClaudeUnavailable(f"Claude does not know the model “{model}”. Check it in the AI assistant tab.") from error
    except anthropic.RateLimitError as error:
        raise ClaudeUnavailable("Claude is rate-limiting this key right now. Wait a minute and try again.") from error
    except anthropic.APIStatusError as error:
        raise ClaudeUnavailable(f"Claude answered with an error ({error.status_code}): {error.message}") from error
    except anthropic.APIConnectionError as error:
        raise ClaudeUnavailable("Could not reach Claude. Check the internet connection.") from error
    if response.stop_reason == "refusal":
        raise ClaudeUnavailable("Claude declined to write this letter.")
    if response.stop_reason == "max_tokens":
        raise ClaudeUnavailable("Claude's reply was cut off before the letter was finished. Try again.")
    text = "".join(block.text for block in response.content if block.type == "text")
    return Reply(text=text, content=list(response.content), model=response.model)


def list_models(api_key: str) -> list[str]:
    try:
        return sorted(model.id for model in anthropic.Anthropic(api_key=api_key).models.list())
    except anthropic.AuthenticationError as error:
        raise ClaudeUnavailable("Claude rejected the API key.") from error
    except anthropic.APIStatusError as error:
        raise ClaudeUnavailable(f"Claude answered with an error ({error.status_code}).") from error
    except anthropic.APIConnectionError as error:
        raise ClaudeUnavailable("Could not reach Claude. Check the internet connection.") from error
