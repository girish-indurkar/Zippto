import json
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, Any
import duckdb

ROOT = Path(__file__).resolve().parent
PARQUET_PATH = ROOT / "outputs" / "delivered_orders.parquet"


def execute_readonly_sql(sql: str):
    """Execute a read-only SELECT query against delivered_orders.parquet."""
    cleaned = sql.strip().rstrip(";")
    if not cleaned.lower().startswith(("select", "with")) or ";" in cleaned:
        raise ValueError("Only a single SELECT query is allowed.")
    con = duckdb.connect(database=":memory:")
    con.execute(f"CREATE TABLE delivered_orders AS SELECT * FROM read_parquet('{PARQUET_PATH.as_posix()}')")
    con.execute("SET enable_external_access=false")
    return con.execute(cleaned).fetchdf().head(50).to_dict(orient="records")


BASES = {
    "Google Gemini": "https://generativelanguage.googleapis.com/v1beta",
    "OpenAI": "https://api.openai.com/v1",
    "xAI Grok": "https://api.x.ai/v1",
    "Groq": "https://api.groq.com/openai/v1",
}
HINTS = {400: "The request or key was rejected.", 401: "The key is invalid.", 403: "The key has no access.",
         404: "This model is not available. Pick another one.", 429: "Rate limit or no quota left on this key."}


def _call(provider, url, key, payload=None):
    headers = {"Content-Type": "application/json", "User-Agent": "zippto-dashboard/1.0"}
    if provider == "Google Gemini":
        headers["x-goog-api-key"] = key
    else:
        headers["Authorization"] = f"Bearer {key}"
    data = json.dumps(payload).encode() if payload else None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers), timeout=60) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as err:
        body = err.read().decode(errors="ignore").replace(key, "***")[:300]
        raise RuntimeError(f"HTTP {err.code}. {HINTS.get(err.code, '')} {body}") from None


def list_models(provider: str, api_key: str):
    """Return the text models this key can use, best default first."""
    if provider == "Google Gemini":
        data = _call(provider, BASES[provider] + "/models?pageSize=500", api_key)
        names = [m["name"].split("/")[-1] for m in data.get("models", [])
                 if "generateContent" in m.get("supportedGenerationMethods", [])]
    else:
        names = [m["id"] for m in _call(provider, BASES[provider] + "/models", api_key).get("data", [])]
    skip = ("tts", "audio", "image", "embed", "whisper", "guard", "moderation", "realtime", "live",
            "transcribe", "dall", "sora", "search", "codex", "instruct", "imagine", "video")
    names = [n for n in names if not any(x in n.lower() for x in skip)]
    want = {"Google Gemini": "flash", "OpenAI": "mini", "xAI Grok": "grok", "Groq": "llama"}[provider]
    return sorted(sorted(names, reverse=True), key=lambda n: (want not in n, "preview" in n))


def ask_ai_analyst(question: str, provider: str, api_key: str, context: Dict[str, Any], model: str) -> Dict[str, Any]:
    """Ask the chosen model for SQL, run it on DuckDB, and return the answer and table."""
    system = (
        "You are a data analyst for Zippto night delivery (00:00-04:00 IST). DuckDB table 'delivered_orders' columns: "
        "order_id, customer_id, store_id, rider_id, city, created_at_ist, hour_ist, window_type ('Night'/'Day'), "
        "is_since_launch (BOOLEAN), order_week_ist, launch_week, gmv, discount, delivery_fee, promised_minutes, "
        "delivered_minutes, is_on_time, refunded_gmv, net_gmv, net_revenue, rider_cost_per_order, packaging_cost. "
        "Reply with only a JSON object with keys 'answer' (short) and 'sql' (one read-only SELECT). "
        f"Verified context: {json.dumps(context)}"
    )
    if provider == "Google Gemini":
        data = _call(provider, f"{BASES[provider]}/models/{model}:generateContent", api_key,
                     {"contents": [{"parts": [{"text": f"{system}\n\nQuestion: {question}"}]}]})
        text = "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"] if not p.get("thought"))
    else:
        payload = {"model": model, "messages": [{"role": "system", "content": system},
                                                {"role": "user", "content": question}]}
        if provider == "Groq":
            payload["max_completion_tokens"] = 900
        data = _call(provider, BASES[provider] + "/chat/completions", api_key, payload)
        text = data["choices"][0]["message"]["content"]
    found = re.search(r"\{.*\}", text, re.S)
    if not found:
        raise RuntimeError("The model did not return SQL. Try again or pick another model.")
    parsed = json.loads(found.group(0), strict=False)
    parsed["tableData"] = []
    if parsed.get("sql"):
        try:
            parsed["tableData"] = execute_readonly_sql(parsed["sql"])
        except Exception as err:
            parsed["sql_error"] = str(err)
    return parsed