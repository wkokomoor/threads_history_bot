import os
from pathlib import Path

from reddit_history_bot.config import load_all_accounts


def test_load_all_accounts(tmp_path):
    cfg_dir = tmp_path / "cfgs"
    cfg_dir.mkdir()
    f = cfg_dir / "a.yaml"
    f.write_text("username: test_user\nclient_id: id\nclient_secret: secret\n")

    accounts = load_all_accounts(str(cfg_dir))
    assert len(accounts) == 1
    assert accounts[0]["username"] == "test_user"
