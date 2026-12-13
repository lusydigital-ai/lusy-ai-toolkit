"""Optional text adapters; SDKs imported only when called."""


def openai_text(prompt: str, *, model: str, client=None) -> str:
    """Call the OpenAI Responses API using the specified model."""
    if client is None:
        from openai import OpenAI
        client = OpenAI()
    response = client.responses.create(model=model, input=prompt)
    return response.output_text


def anthropic_text(prompt: str, *, model: str, max_tokens: int = 1024, client=None) -> str:
    """Call the Anthropic Messages API and collect text blocks."""
    if client is None:
        from anthropic import Anthropic
        client = Anthropic()
    response = client.messages.create(model=model, max_tokens=max_tokens,
                                      messages=[{"role": "user", "content": prompt}])
    return "".join(block.text for block in response.content if block.type == "text")
