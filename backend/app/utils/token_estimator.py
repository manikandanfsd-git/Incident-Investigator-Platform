"""A cheap, approximate token count. Used only to decide whether a prompt is
long enough to benefit from Anthropic prompt caching and for observability
logging — NOT for billing-accurate accounting, which would require the
model's real tokenizer."""


def estimate_token_count(text: str) -> int:
    return max(1, len(text) // 4)
