import json
import sys

from . import JSONRepairError, parse_llm_json


def main() -> int:
    keys = sys.argv[1:]
    try:
        data = parse_llm_json(sys.stdin.read(), keys)
    except JSONRepairError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(json.dumps(data, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
