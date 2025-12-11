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


def search_and_comment_on_thread(rc: RedditClient, ollama: OllamaClient, acc: Dict[str, Any], preview: bool = True) -> bool:
    """
    Search for threads matching keywords and generate a fact-checking comment.
    
    Returns:
        True if action was taken, False otherwise
    """
    keywords = acc.get("search_keywords", [])
    subreddits = acc.get("allowed_subreddits", [])
    
    if not keywords or not subreddits:
        logger.warning("Account %s missing search_keywords or allowed_subreddits", acc.get("username"))
        return False
    
    # Pick a random keyword and subreddit
    keyword = random.choice(keywords)
    subreddit = random.choice(subreddits)
    
    logger.info("Searching in %s for: %s", subreddit, keyword)
    threads = rc.search_threads(subreddit, keyword, limit=5, time_filter="day")
    
    if not threads:
        logger.info("No threads found for keyword: %s in %s", keyword, subreddit)
        return False
    
    # Pick a random thread from results
    thread = random.choice(threads)
    
    # Generate fact-checking prompt
    tone = acc.get("personality", {}).get("tone", "friendly")
    prompt = ollama.generate_fact_check_prompt(
        thread_title=thread["title"],
        thread_body=thread["selftext"],
        account_tone=tone
    )
    
    # Generate comment using LLM
    comment_text = ollama.generate(model=acc.get("model", "llama3.2:3b"), prompt=prompt)
    
    db = SessionLocal()
    try:
        if preview:
            # Store as preview
            log = CommentLog(
                account=acc.get("username"),
                reddit_id=f"preview_{thread['id']}",
                body=comment_text,
                status="preview"
            )
            db.add(log)
            db.commit()
            logger.info("Preview comment for thread '%s': %s", thread["title"][:60], comment_text[:150])
        else:
            # Post the comment for real
            try:
                rc.submit_comment(thread["id"], comment_text)
                log = CommentLog(
                    account=acc.get("username"),
                    reddit_id=thread["id"],
                    body=comment_text,
                    status="posted"
                )
                db.add(log)
                db.commit()
                logger.info("Posted comment to thread '%s'", thread["title"][:60])
            except Exception as e:
                log = CommentLog(
                    account=acc.get("username"),
                    reddit_id=f"failed_{thread['id']}",
                    body=comment_text,
                    status="failed"
                )
                db.add(log)
                db.commit()
                logger.exception("Failed to post comment to thread '%s': %s", thread["title"][:60], e)
                return False
    finally:
        db.close()
    
    return True


def perform_actions_for_account(acc: Dict[str, Any], preview: bool = True):
    ollama = OllamaClient()
    rc = RedditClient(acc)

    max_actions = acc.get("schedule", {}).get("max_actions_per_run", 1)
    actions = 0

    while actions < max_actions:
        # Try to search and comment on a thread
        if search_and_comment_on_thread(rc, ollama, acc, preview):
            actions += 1
        else:
            # If search failed, break out to avoid infinite loop
            break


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

