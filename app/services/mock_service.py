import json
from functools import lru_cache
from pathlib import Path


@lru_cache
def load_mock_result():
    path = Path(__file__).resolve().parent.parent / "data" / "mock_response.json"
    return json.loads(path.read_text(encoding="utf-8"))

