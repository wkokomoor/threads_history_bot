# reddit_history_bot

Automated Reddit account management tool for building karma through scheduled interactions. Uses local LLMs (Ollama) to generate contextual comments and tracks all activity in PostgreSQL.

## Overview

The goal is to use Reddit APIs to build "Karma" by interacting with a select group of subreddits. Configured Reddit bot accounts write comments on existing posts, upvote/downvote, and build engagement. Once accounts have sufficient karma, they can be used for phase 2 (podcast promotion).

## Features

- **Multi-account support** — manage multiple Reddit accounts with individual configurations.
- **YAML-based configuration** — define allowed subreddits, comment styles, and personality traits per account.
- **Local LLM integration** — uses Ollama with Meta's Llama 3.2 3B for comment generation (no API keys required).
- **Scheduled automation** — configurable interval-based actions for each account via APScheduler.
- **Safe preview mode** — generate and preview comments before posting (default behavior).
- **Activity logging** — all interactions logged to PostgreSQL with status tracking (preview/posted/failed).
- **Container-ready** — Docker Compose orchestration for Ollama, PostgreSQL, and the app.

## Architecture

- **Language:** Python 3.11+
- **LLM:** Ollama (local, self-hosted) with `llama3.2:3b`
- **Storage:** PostgreSQL for comment logs and metadata
- **Scheduling:** APScheduler for interval-based job execution
- **Containerization:** Docker & Docker Compose for easy deployment
- **Reddit API:** PRAW (Python Reddit API Wrapper)

## Quick Start

### Prerequisites

- Docker & Docker Compose
- 2GB+ free disk space (for Ollama model)
- Network access (initial model download from Ollama)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/wkokomoor/reddit_history_bot.git
cd reddit_history_bot
```

2. Copy the example environment file:
```bash
cp .env.example .env
```

3. Configure your Reddit account(s) by creating YAML files in `configs/`. Start with `configs/example_account.yaml`:
```yaml
username: your_bot_username
client_id: your_reddit_client_id
client_secret: your_reddit_client_secret
password: your_reddit_password
user_agent: "reddit_history_bot/0.1 by your_username"
allowed_subreddits:
  - subreddit_1
  - subreddit_2
comment_styles:
  - "friendly_helpful"
personality:
  tone: friendly
  verbosity: short
schedule:
  interval_minutes: 60
  max_actions_per_run: 1
```

4. Start all services:
```bash
docker compose up --build -d
```

5. Check that Ollama is running and has the model:
```bash
curl http://localhost:11434/api/tags
```

6. Test the app (single-pass preview generation):
```bash
docker compose exec app python -m reddit_promo.main --config-dir ./configs
```

### Usage

**Run single preview pass:**
```bash
docker compose exec app python -m reddit_history_bot.main --config-dir ./configs
```

**Run scheduler (respects `schedule.interval_minutes` per account):**
```bash
docker compose exec app python -m reddit_history_bot.main --schedule
```

**Enable live posting (DANGEROUS — comments will actually post):**
```bash
docker compose exec app python -m reddit_history_bot.main --schedule --no-preview
```

**Check generated comments in the database:**
```bash
docker compose exec db psql -U postgres -d reddit_history_bot -c "SELECT * FROM comment_logs LIMIT 10;"
```

## Configuration

Each account is configured via a YAML file in `configs/`. See `configs/example_account.yaml` for all available options.

### Key Fields

- `username`, `client_id`, `client_secret`, `password` — Reddit API credentials.
- `user_agent` — Required by Reddit API.
- `allowed_subreddits` — List of subreddits where the bot can interact.
- `comment_styles` — Personality templates for comment generation.
- `personality.tone` — Overall tone (friendly, professional, etc.).
- `schedule.interval_minutes` — How often this account's job runs.
- `schedule.max_actions_per_run` — Max comments per run.

## Environment Variables

See `.env.example` for all variables:

- `DATABASE_URL` — PostgreSQL connection string.
- `OLLAMA_HOST` — Ollama server endpoint (default: `http://ollama:11434`).
- `OLLAMA_MODEL` — Model to provision (default: `llama3.2:3b`).

## Development

### Local Setup (without Docker)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

### Running Tests

```bash
pytest
```

### Code Quality

```bash
make lint      # ruff + black + isort check
make format    # auto-format with black and isort
make test      # run pytest
```

### Pre-commit Hooks

```bash
make pre-commit
```

## Project Structure

```
.
├── src/reddit_promo/
│   ├── __init__.py
│   ├── config.py          # YAML account loader
│   ├── db.py              # SQLAlchemy models & Postgres setup
│   ├── llm.py             # Ollama client
│   ├── main.py            # CLI entry point
│   ├── reddit_client.py    # PRAW wrapper
│   └── scheduler.py        # APScheduler job runner
├── docker/
│   └── ollama/            # Custom Ollama Dockerfile
├── configs/               # Account YAML files (gitignored)
├── tests/                 # Unit tests
├── docker-compose.yml     # Orchestration
├── Dockerfile             # App container
├── pyproject.toml         # Project metadata & tool config
├── requirements.txt       # Production dependencies
├── requirements-dev.txt   # Development dependencies
└── README.md              # This file
```

## Safety & Limitations

- **Preview mode (default)** — comments are generated and stored but NOT posted to Reddit.
- **Rate limiting** — not yet implemented; manual account setup prevents abuse.
- **Subreddit filtering** — only accounts post to their allowed subreddits.
- **Model-generated content** — Llama 3.2 3B generates contextual but not guaranteed safe content; review previews before enabling live mode.

## Known Issues & TODOs

- **Live posting** — target submission selection and safe posting logic not yet fully implemented.
- **Rate limiting** — per-account/subreddit daily posting limits needed before production use.
- **Alembic migrations** — DB schema changes should use proper migrations.
- **Health checks** — docker-compose health checks for Ollama readiness could be improved.

## Roadmap

1. **Phase 1 (current)** — Karma building via scheduled comments.
2. **Phase 2** — Use grown accounts to promote podcast content.
3. **Phase 3 (future)** — Multi-region deployment, advanced targeting, analytics dashboard.

## Contributing

Pull requests welcome. For major changes, open an issue first.

## License

Unlicensed (modify as needed).

## Disclaimer

This tool is for educational and authorized use only. Ensure you comply with:
- Reddit's Terms of Service and API usage policies.
- Local laws regarding automated posting and bot activity.
- Community guidelines of any subreddit you interact with.

**Misuse can result in account bans and legal consequences.**

