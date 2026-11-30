"""Gemini and Groq clients: JSON output, pacing, retries, daily cap and response cache."""
import datetime as dt
import hashlib
import json
import os
import re
import threading
import time

import httpx

from . import config


class LLMError(RuntimeError):
    pass


_lock = threading.Lock()
_last_call = {"gemini": 0.0, "groq": 0.0}


def _usage_file():
    return config.CACHE_DIR / "usage.json"


def usage_today():
    try:
        data = json.loads(_usage_file().read_text())
    except (OSError, ValueError):
        data = {}
    return data.get(dt.date.today().isoformat(), {"gemini": 0, "groq": 0})


def _reserve(provider):
    """Count the call against today's cap and wait for the pacing interval."""
    with _lock:
        counts = usage_today()
        if counts[provider] >= config.DAILY_CAP[provider]:
            raise LLMError(f"Daily {provider} cap of {config.DAILY_CAP[provider]} calls reached. "
                           "It resets tomorrow.")
        counts[provider] += 1
        config.CACHE_DIR.mkdir(exist_ok=True)
        _usage_file().write_text(json.dumps({dt.date.today().isoformat(): counts}))
        wait = _last_call[provider] + config.MIN_INTERVAL[provider] - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        _last_call[provider] = time.monotonic()


def parse_json(text):
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    try:
        data = json.loads(text)
    except ValueError as e:
        raise LLMError(f"Model returned invalid JSON: {e}") from e
    if isinstance(data, list):  # some replies drop the outer object
        data = {"items": data, "verdicts": data, "findings": data, "claims": data}
    if not isinstance(data, dict):
        raise LLMError("Model returned JSON that is not an object.")
    return data


def _post(provider, url, headers, body):
    last = "no response"
    for attempt in range(4):
        _reserve(provider)
        try:
            r = httpx.post(url, headers=headers, json=body, timeout=90)
        except httpx.HTTPError as e:
            last = type(e).__name__
        else:
            if r.status_code == 200:
                return r.json()
            last = f"HTTP {r.status_code}: {r.text[:200]}"
            if r.status_code not in (429, 500, 502, 503, 504) and "json_validate_failed" not in r.text:
                break
            retry = r.headers.get("retry-after", "")
            if retry.replace(".", "", 1).isdigit():
                if float(retry) > 60:
                    break  # daily limit, not a short per-minute pause
                time.sleep(float(retry))
                continue
        if attempt < 3:
            time.sleep(5 * (attempt + 1))
    raise LLMError(f"{provider} request failed. {last}")


def _gemini(system, user, temperature, json_mode=True):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise LLMError("GEMINI_API_KEY is missing from .env")
    data = _post(
        "gemini",
        f"https://generativelanguage.googleapis.com/v1beta/models/{config.WRITER_MODEL}:generateContent",
        {"x-goog-api-key": key},
        {"systemInstruction": {"parts": [{"text": system}]},
         "contents": [{"role": "user", "parts": [{"text": user}]}],
         "generationConfig": {"temperature": temperature,
                              **({"responseMimeType": "application/json"} if json_mode else {})}},
    )
    try:
        parts = data["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError) as e:
        raise LLMError("Gemini returned no answer (it may have been blocked).") from e
    return "".join(p.get("text", "") for p in parts)


def _groq(system, user, temperature):
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise LLMError("GROQ_API_KEY is missing from .env")
    data = _post(
        "groq",
        "https://api.groq.com/openai/v1/chat/completions",
        {"Authorization": f"Bearer {key}"},
        {"model": config.JUDGE_MODEL, "temperature": temperature, "reasoning_effort": "low",
         "response_format": {"type": "json_object"},
         "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]},
    )
    return data["choices"][0]["message"]["content"]


def ask_json(provider, system, user, temperature=0.0, cache=True):
    model = config.WRITER_MODEL if provider == "gemini" else config.JUDGE_MODEL
    key = hashlib.sha256(json.dumps([model, system, user, temperature]).encode()).hexdigest()
    path = config.CACHE_DIR / "llm" / f"{key}.json"
    if cache and path.exists():
        return json.loads(path.read_text())
    call = _gemini if provider == "gemini" else _groq
    try:
        result = parse_json(call(system, user, temperature))
    except LLMError as e:
        if "invalid JSON" not in str(e):
            raise
        result = parse_json(call(system, user + "\n\nReturn one valid JSON object only.", temperature))
    if cache:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(result))
    return result


def ask_text(user, temperature=0.2):
    """Plain-text call, used only to benchmark the single-prompt baseline."""
    return _gemini("You are a helpful assistant.", user, temperature, json_mode=False)
