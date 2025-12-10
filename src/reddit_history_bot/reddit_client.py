from typing import Dict, Any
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
