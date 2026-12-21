# Azure Agentic AI Console

A lightweight Agentic AI web application deployed on **Microsoft Azure** (Ubuntu VM) using **FastAPI**, **Nginx** (reverse proxy), **systemd**, and **PostgreSQL** logging. Built for the **System and Network Administration** cloud infrastructure assignment.

## Architecture Overview
- **Cloud Provider:** Microsoft Azure (Ubuntu VM, default VNet/Subnet, NSG allowing ports `22`, `80`, `443`)
- **Public IP:** `172.128.35.78`
- **Web Server / Reverse Proxy:** Nginx (`80` → `127.0.0.1:8000`)
- **Application:** Python FastAPI running via Uvicorn & `systemd` (`agentic-ai.service`) as non-root user `aiadmin`
- **Database:** PostgreSQL (`agentic_ai` database, least-privilege `agent_user`, `agent_logs` table)

## Built-in Agent Tools
1. **`system_health_check`** — Returns live Linux load averages and root disk usage.
2. **`calculator`** — Evaluates arithmetic expressions submitted through the web UI.

All prompts, selected tools, results, and timestamps are logged directly to PostgreSQL (`agent_logs`).

## Project Structure
```text
.
├── main.py              # FastAPI app, agent tools, web UI, PostgreSQL logging
├── requirements.txt     # Python dependencies
├── .env.example         # Environment variable template (no real secrets)
├── .gitignore           # Excludes secrets, keys, and virtualenvs
└── README.md
