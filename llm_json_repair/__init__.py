"""Extract and repair JSON from raw LLM output.

LLMs often wrap JSON in markdown fences, add prose around it, or leave
trailing commas. `parse_llm_json` pulls out the first JSON object/array,
fixes common mistakes, and checks required keys.
"""
import json
import re

__all__ = ["parse_llm_json", "extract_json_block", "repair", "JSONRepairError"]


class JSONRepairError(ValueError):
    pass


_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL | re.IGNORECASE)


def extract_json_block(text: str) -> str:
    """Return the first balanced {...} or [...] block in text."""
    m = _FENCE.search(text)
    if m:
        text = m.group(1)
    start = min((i for i in (text.find("{"), text.find("[")) if i != -1), default=-1)
    if start == -1:
        raise JSONRepairError("no JSON object or array found")
    depth, in_str, esc = 0, False, False
    for i in range(start, len(text)):
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c in "{[":
            depth += 1
        elif c in "}]":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    # unbalanced: close what is open
    return _close_open(text[start:])


def _close_open(s: str) -> str:
    stack, in_str, esc = [], False, False
    for c in s:
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c in "{[":
            stack.append("}" if c == "{" else "]")
        elif c in "}]" and stack:
            stack.pop()
    if in_str:
        s += '"'
    return s + "".join(reversed(stack))


def repair(s: str) -> str:
    """Fix trailing commas, smart quotes and Python literals."""
    s = s.replace("“", '"').replace("”", '"')
    s = re.sub(r",\s*([}\]])", r"\1", s)
    s = re.sub(r"\bTrue\b", "true", s)
    s = re.sub(r"\bFalse\b", "false", s)
    s = re.sub(r"\bNone\b", "null", s)
    return s


def parse_llm_json(text: str, required_keys=()):
    """Parse JSON from LLM output; raise JSONRepairError if it can't."""
    block = extract_json_block(text)
    for candidate in (block, repair(block)):
        try:
            data = json.loads(candidate)
            break
        except json.JSONDecodeError:
            continue
    else:
        raise JSONRepairError("could not repair JSON")
    if required_keys:
        if not isinstance(data, dict):
            raise JSONRepairError("expected an object for required keys")
        missing = [k for k in required_keys if k not in data]
        if missing:
            raise JSONRepairError(f"missing keys: {missing}")
    return data
