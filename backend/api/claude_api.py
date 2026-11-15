"""Everything about Anthropic's Claude API, which writes the cover letters. The key comes from settings."""
from dataclasses import dataclass

import anthropic

from config.settings import get_settings

# Models that can hand a declined request to another model on the server.
WITH_FALLBACK = ("claude-fable-5", "claude-opus-5", "claude-sonnet-5-5")


class ClaudeUnavailable(Exception):
    """Raised with a plain-language reason when Claude cannot be reached or will not answer."""


@dataclass
class Reply:
    text: str
    content: list  # the reply exactly as received, to send back if a correction is needed
    model: str


def has_key() -> bool:
    return bool(get_settings().anthropic_api_key)


def ask_claude(system: str, messages: list[dict]) -> Reply:
    settings = get_settings()
    if not settings.anthropic_api_key:
        raise ClaudeUnavailable("No Claude API key is set. Add ANTHROPIC_API_KEY to the .env file and restart the app.")
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
    extra = {}
    if settings.letter_model.startswith(WITH_FALLBACK):
        extra = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}
    try:
        response = client.beta.messages.create(
            model=settings.letter_model, max_tokens=16000, system=system, messages=messages,
            output_config={"effort": "high"}, **extra,
        )
    except anthropic.AuthenticationError as error:
        raise ClaudeUnavailable("Claude rejected the API key. Check ANTHROPIC_API_KEY in the .env file.") from error
    except anthropic.PermissionDeniedError as error:
        raise ClaudeUnavailable("The API key is not allowed to use this model.") from error
    except anthropic.NotFoundError as error:
        raise ClaudeUnavailable(f"Claude does not know the model “{settings.letter_model}”. Check GAJ_LETTER_MODEL.") from error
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
