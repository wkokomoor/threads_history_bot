Development notes

Quick start (local):

1. Create and activate a virtualenv (recommended):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Configure an example account in `configs/` using `configs/example_account.yaml`.

3. Start Ollama locally and ensure the model `llama-3.2-3b` is available.

4. Run the project in dry-run mode (no posting):

```bash
python -m reddit_history_bot.main --config-dir ./configs
```

5. To allow live posting (dangerous), pass `--no-dry-run` and ensure credentials are correct.

Docker-compose (Ollama + Postgres + app)

1. Copy `.env.example` to `.env` and adjust values if needed.

2. Start all services with docker-compose:

```bash
docker compose up --build
```

3. The Ollama service is exposed on port `11434` and the app will use the `OLLAMA_HOST` env var to connect.

Notes:
- The Ollama service image is built from `docker/ollama` and will attempt to pull the model specified in `OLLAMA_MODEL` on first run.

Notes on provisioning:
- The entrypoint runs `ollama pull $OLLAMA_MODEL` if the model is not already present in the Ollama data directory.
- Model download may require network access and disk space; large models can take time to download.
- If the base `ollama` image or CLI flags differ in your environment, adjust `docker/ollama/entrypoint.sh` accordingly.
- You'll still need to ensure account YAMLs are present in `./configs` and `DATABASE_URL` points to the Postgres container (default provided in `.env.example`).

