# llm-json-repair

Small Python library to get clean JSON out of raw LLM output.

LLM responses often wrap JSON in markdown fences, add text around it,
leave trailing commas, use `True`/`None`, or get cut off mid-object.
`llm-json-repair` handles these cases and can check required keys,
so tool-calling and structured-output pipelines fail less.

## Use

```python
from llm_json_repair import parse_llm_json

raw = 'Here you go:\n```json\n{"intent": "refund", "confidence": 0.9,}\n```'
data = parse_llm_json(raw, required_keys=["intent"])
# {'intent': 'refund', 'confidence': 0.9}
```

CLI:

```bash
echo '{"a": 1,}' | python -m llm_json_repair a
```

## What it fixes

- markdown ```json fences and surrounding prose
- trailing commas
- Python literals `True`, `False`, `None`
- smart quotes
- truncated output (closes open strings, objects and arrays)

## Tests

```bash
pip install pytest
pytest
```

No dependencies. MIT license.
