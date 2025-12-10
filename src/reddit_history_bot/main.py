import argparse
import os
from pathlib import Path

from .config import load_all_accounts
from .reddit_client import RedditClient
from .llm import OllamaClient
from .db import init_db, SessionLocal, CommentLog


def run_once(config_dir: str, preview: bool = True):
    accounts = load_all_accounts(config_dir)
    print(f"Loaded {len(accounts)} account(s)")

    init_db()

    ollama = OllamaClient()

    for acc in accounts:
        print(f"Account: {acc.get('username')}")
        # Example prompt generation
        prompt = acc.get("prompt") or "Write a short friendly helpful Reddit comment about why people should try new podcasts."
        text = ollama.generate(model=acc.get("model", "llama3.2:3b"), prompt=prompt)
        print("Generated text (truncated):", text[:200])

        if preview:
            print("Preview mode: not posting")
        else:
            # Placeholder: require implementation for selecting a target to post to
            print("Live mode requested, but no posting target implemented. Use scheduler for planned runs.")


def main():
    parser = argparse.ArgumentParser(description="reddit_history_bot runner")
    parser.add_argument("--config-dir", default="./configs", help="Directory with account YAML files")
    parser.add_argument("--no-preview", action="store_true", help="Allow live actions (DANGER)")
    parser.add_argument("--schedule", action="store_true", help="Run as a scheduler that triggers accounts on their configured intervals")

    args = parser.parse_args()

    preview = not args.no_preview
    if args.schedule:
        # run scheduler and block
        from .scheduler import start_scheduler

        start_scheduler(config_dir=args.config_dir, preview=preview)
    else:
        run_once(args.config_dir, preview=preview)


if __name__ == "__main__":
    main()
