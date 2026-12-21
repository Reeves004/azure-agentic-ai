import os, re, shutil
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
from dotenv import load_dotenv
import psycopg2

load_dotenv("/opt/agentic-ai/.env")
app = FastAPI(title="Azure Agentic AI")

def get_conn():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "agentic_ai"),
        user=os.getenv("DB_USER", "agent_user"),
        password=os.getenv("DB_PASS", ""),
    )

def tool_system_health() -> str:
    load1, load5, load15 = os.getloadavg()
    total, used, free = shutil.disk_usage("/")
    return (
        f"Load avg (1m/5m/15m): {load1:.2f}, {load5:.2f}, {load15:.2f} | "
        f"Root disk: {used // (1024**3)}G used / {total // (1024**3)}G total ({free // (1024**3)}G free)"
    )

def tool_calculator(prompt: str) -> str:
    expr = "".join(re.findall(r"[0-9+\-*/().\s]", prompt)).strip()
    if not expr or not re.fullmatch(r"[0-9+\-*/().\s]+", expr):
        return "No valid arithmetic expression found."
    return f"{expr} = {eval(expr, {'__builtins__': {}}, {})}"

def run_agent(prompt: str):
    p = prompt.lower()
    if any(k in p for k in ["health", "cpu", "disk", "load", "memory", "status"]):
        return "system_health_check", tool_system_health()
    return "calculator", tool_calculator(prompt)

def save_log(prompt: str, tool_used: str, result: str):
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO agent_logs (user_prompt, tool_used, result) VALUES (%s, %s, %s)",
                    (prompt, tool_used, result),
                )
    finally:
        conn.close()

def fetch_logs():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, user_prompt, tool_used, result, created_at FROM agent_logs ORDER BY id DESC LIMIT 10")
            return cur.fetchall()
    finally:
        conn.close()

@app.get("/", response_class=HTMLResponse)
def index():
    rows = "".join(
        f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td><td>{r[4]}</td></tr>"
        for r in fetch_logs()
    )
    return f"""
    <html><body style="font-family:sans-serif;max-width:900px;margin:2rem auto;">
      <h2>Azure Agentic AI Console</h2>
      <form method="post" action="/run">
        <input name="prompt" placeholder="e.g. check server health or 25 * 4 + 10" style="width:70%;padding:8px;" required />
        <button type="submit" style="padding:8px 16px;">Run Agent</button>
      </form>
      <h3>Recent Execution Logs (PostgreSQL)</h3>
      <table border="1" cellpadding="6" cellspacing="0" width="100%">
        <tr><th>ID</th><th>Prompt</th><th>Tool</th><th>Result</th><th>Time</th></tr>
        {rows}
      </table>
    </body></html>
    """

@app.post("/run", response_class=HTMLResponse)
def run_endpoint(prompt: str = Form(...)):
    tool_used, result = run_agent(prompt)
    save_log(prompt, tool_used, result)
    return index()
