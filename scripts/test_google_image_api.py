#!/usr/bin/env python3

import base64
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path


API_ROOT = "https://generativelanguage.googleapis.com/v1beta"


def load_local_env(path: Path) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def api_request(url: str, api_key: str, payload: dict | None = None) -> dict:
    data = None
    headers = {"x-goog-api-key": api_key}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            details = json.loads(body).get("error", {})
            message = details.get("message", body)
        except json.JSONDecodeError:
            message = body
        print(f"Google API request failed ({exc.code}): {message}", file=sys.stderr)
        raise SystemExit(1) from exc
    except urllib.error.URLError as exc:
        print(f"Google API connection failed: {exc.reason}", file=sys.stderr)
        raise SystemExit(1) from exc


def main() -> int:
    load_local_env(Path(__file__).resolve().parents[1] / ".env")
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print(
            "Missing GEMINI_API_KEY (or GOOGLE_API_KEY). "
            "Set it locally in the environment or in .env.",
            file=sys.stderr,
        )
        return 2

    model = os.environ.get("GOOGLE_AI_IMAGE_MODEL", "gemini-2.5-flash-image")
    prompt = os.environ.get(
        "GOOGLE_AI_TEST_PROMPT",
        "Une illustration simple d'un microscope en bande dessinée éducative.",
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
    }

    result = api_request(
        f"{API_ROOT}/models/{model}:generateContent",
        api_key,
        payload,
    )

    for candidate in result.get("candidates", []):
        for part in candidate.get("content", {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                mime_type = inline.get("mimeType") or inline.get("mime_type", "")
                extension = "png" if "png" in mime_type else "img"
                output = Path(__file__).resolve().parents[1] / f"google-image-test.{extension}"
                output.write_bytes(base64.b64decode(inline["data"]))
                print(f"Image saved to {output}")
                return 0

    print("The API responded successfully but returned no image.", file=sys.stderr)
    print(json.dumps(result, ensure_ascii=False)[:4000], file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
