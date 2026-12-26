import json
import urllib.request
from pathlib import Path
from typing import Dict, Any
import duckdb

ROOT = Path(__file__).resolve().parent
PARQUET_PATH = ROOT / "outputs" / "delivered_orders.parquet"


def execute_readonly_sql(sql: str):
    """Execute a read-only SELECT query against delivered_orders.parquet."""
    cleaned = sql.strip().rstrip(";")
    if not cleaned.lower().startswith("select") and not cleaned.lower().startswith("with"):
        return []
    con = duckdb.connect(database=":memory:")
    con.execute(f"CREATE VIEW delivered_orders AS SELECT * FROM read_parquet('{PARQUET_PATH.as_posix()}')")
    df = con.execute(cleaned).fetchdf()
    return df.head(50).to_dict(orient="records")


def ask_ai_analyst(
    question: str,
    provider: str,
    api_key: str,
    context: Dict[str, Any],
) -> Dict[str, Any]:
    """Query an LLM (Gemini, OpenAI, xAI Grok, or Groq), execute its SQL on DuckDB, and return answer + table."""
    system_prompt = (
        "You are a Senior Data Analyst for Zippto Night Owl (10-minute grocery delivery, 00:00-04:00 IST). "
        "Table 'delivered_orders' has columns: order_id, customer_id, store_id, rider_id, city, created_at_ist, "
        "hour_ist, window_type ('Night'/'Day'), is_since_launch (BOOLEAN), order_week_ist, launch_week, "
        "gmv, discount, delivery_fee, promised_minutes, delivered_minutes, is_on_time, refunded_gmv, net_gmv, "
        "net_revenue, rider_cost_per_order, packaging_cost. "
        "Return a valid JSON object with keys: "
        '"answer" (concise executive answer) and '
        '"sql" (a valid, read-only DuckDB SELECT query against delivered_orders).\n\n'
        f"Verified Context:\n{json.dumps(context)}"
    )

    if provider == "Google Gemini":
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": f"{system_prompt}\n\nUser Question: {question}"}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            parsed = json.loads(data["candidates"][0]["content"]["parts"][0]["text"])
    else:
        endpoints = {
            "OpenAI": ("https://api.openai.com/v1/chat/completions", "gpt-4o-mini"),
            "xAI Grok": ("https://api.x.ai/v1/chat/completions", "grok-2-latest"),
            "Groq": ("https://api.groq.com/openai/v1/chat/completions", "llama-3.3-70b-versatile"),
        }
        url, model = endpoints[provider]
        payload = {
            "model": model,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question},
            ],
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            },
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            parsed = json.loads(data["choices"][0]["message"]["content"])

    sql = parsed.get("sql", "")
    table_data = []
    if sql:
        try:
            table_data = execute_readonly_sql(sql)
        except Exception as e:
            parsed["sql_error"] = str(e)
    parsed["tableData"] = table_data
    return parsed
