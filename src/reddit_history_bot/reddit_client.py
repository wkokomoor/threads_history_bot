from typing import Dict, Any, List, Optional
import praw


class RedditClient:
    def __init__(self, account_cfg: Dict[str, Any]):
        self.cfg = account_cfg
        self.reddit = praw.Reddit(
            client_id=account_cfg.get("client_id"),
            client_secret=account_cfg.get("client_secret"),
            username=account_cfg.get("username"),
            password=account_cfg.get("password"),
            user_agent=account_cfg.get("user_agent"),
        )

    def submit_comment(self, thing_id: str, body: str):
        item = self.reddit.comment(id=thing_id)
        return item.reply(body)

    def upvote(self, thing_fullname: str):
        item = self.reddit.comment(thing_fullname) if thing_fullname.startswith("t1_") else self.reddit.submission(thing_fullname)
        item.upvote()

    def downvote(self, thing_fullname: str):
        item = self.reddit.comment(thing_fullname) if thing_fullname.startswith("t1_") else self.reddit.submission(thing_fullname)
        item.downvote()

    def search_threads(self, subreddit: str, query: str, limit: int = 10, time_filter: str = "day") -> List[Dict[str, Any]]:
        """
        Search for threads in a subreddit matching the query.
        
        Args:
            subreddit: Subreddit name
            query: Search query string
            limit: Maximum number of results to return
            time_filter: Time filter for search (hour, day, week, month, year, all)
        
        Returns:
            List of submission dictionaries with id, title, selftext, and url
        """
        try:
            sub = self.reddit.subreddit(subreddit)
            results = []
            for submission in sub.search(query, time_filter=time_filter, limit=limit):
                results.append({
                    "id": submission.id,
                    "title": submission.title,
                    "selftext": submission.selftext,
                    "url": submission.url,
                    "author": submission.author.name if submission.author else "[deleted]",
                    "created_utc": submission.created_utc,
                    "score": submission.score,
                    "num_comments": submission.num_comments,
                })
            return results
        except Exception as e:
            print(f"Error searching subreddit {subreddit}: {e}")
            return []
