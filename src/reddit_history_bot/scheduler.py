from typing import Dict, Any
import random
import logging

from apscheduler.schedulers.blocking import BlockingScheduler

from .config import load_all_accounts
from .llm import OllamaClient
from .reddit_client import RedditClient
from .db import SessionLocal, CommentLog, init_db

logger = logging.getLogger(__name__)


def generate_comment_for_account(ollama: OllamaClient, acc: Dict[str, Any]) -> str:
    # Simple prompt templating; in future incorporate account.comment_styles
    topics = acc.get("allowed_subreddits", [])
    prompt = f"Write a short friendly helpful Reddit comment for subreddit list {topics}."
    return ollama.generate(model=acc.get("model", "llama3.2:3b"), prompt=prompt)


def perform_actions_for_account(acc: Dict[str, Any], preview: bool = True):
    ollama = OllamaClient()
    rc = RedditClient(acc)

    max_actions = acc.get("schedule", {}).get("max_actions_per_run", 1)
    subreddits = acc.get("allowed_subreddits", [])
    actions = 0

    db = SessionLocal()
    try:
        while actions < max_actions and subreddits:
            subreddit = random.choice(subreddits)
            # For now generate a comment, in future search for posts to reply to
            text = generate_comment_for_account(ollama, acc)

            if preview:
                # store a preview entry
                log = CommentLog(account=acc.get("username"), reddit_id=f"preview_{random.randint(1,999999)}", body=text, status="preview")
                db.add(log)
                db.commit()
                logger.info("Preview stored for %s (subreddit=%s)", acc.get("username"), subreddit)
            else:
                # In live mode: find a post to reply to — placeholder behavior
                # TODO: implement search for a submission id to reply to
                try:
                    # placeholder: this won't post without a target id; real implementation needed
                    logger.info("Would post for %s to %s: %s", acc.get("username"), subreddit, text[:120])
                    # rc.submit_comment(thing_id, text)
                    log = CommentLog(account=acc.get("username"), reddit_id="posted_placeholder", body=text, status="posted")
                    db.add(log)
                    db.commit()
                except Exception as e:
                    db.rollback()
                    log = CommentLog(account=acc.get("username"), reddit_id="failed_placeholder", body=text, status="failed")
                    db.add(log)
                    db.commit()
                    logger.exception("Posting failed for %s", acc.get("username"))

            actions += 1

    finally:
        db.close()


def start_scheduler(config_dir: str = "./configs", preview: bool = True):
    init_db()
    accounts = load_all_accounts(config_dir)
    if not accounts:
        logger.warning("No accounts found in %s", config_dir)

    scheduler = BlockingScheduler()

    for acc in accounts:
        sched = acc.get("schedule", {})
        interval = sched.get("interval_minutes", 60)
        # schedule a job: run perform_actions_for_account every `interval` minutes
        scheduler.add_job(perform_actions_for_account, 'interval', minutes=interval, args=[acc, preview], id=f"job_{acc.get('username')}")
        logger.info("Scheduled account %s every %s minutes (preview=%s)", acc.get("username"), interval, preview)

    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped")
