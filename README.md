# LUSY AI Toolkit

Small, provider-neutral Python utilities for reliable AI workflow automation. An early-stage open-source project by [LUSY Digital](https://lusydigital.ro), licensed under MIT.

## Features
- Strict JSON object parsing for model responses, including fenced JSON.
- Bounded exponential retries for explicitly selected transient exceptions.
- Recursive redaction of common credential fields in structured logs.
- Optional adapters for the OpenAI and Anthropic Python SDKs.

## Quick start

Requires Python 3.10 or later. Core utilities have no third-party dependencies. From a clone of this repository:

```python
from lusy_ai_toolkit import parse_object, redact, retry

data = parse_object('{"category":"support","priority":2}')
safe_log = redact({"api_key": "secret", "result": data})
result = retry(lambda: data, retry_on=(TimeoutError,))
print(safe_log)
```

For optional provider adapters, install the relevant SDK (`pip install openai` or `pip install anthropic`), configure its API key using the provider's environment variable, and supply a model available to your account.

```python
from lusy_ai_toolkit.providers import anthropic_text, openai_text

# Each call may incur provider charges. Replace the model placeholder.
# text = anthropic_text("Classify this request", model="YOUR_MODEL_ID")
# text = openai_text("Classify this request", model="YOUR_MODEL_ID")
```

Run tests with `python -m unittest discover -s tests -v`.

## Safety and scope
Redaction covers matching dictionary keys only, not secrets embedded in free text or unknown field names. Do not log raw credentials or sensitive inputs. Retry only operations safe to repeat; repeated model calls can incur charges. JSON parsing does not perform schema validation. The provider adapters return plain text only.

This is an initial implementation, not a production-ready agent framework. Contributions, bug reports and feedback are welcome. No usage or adoption metrics are claimed.
