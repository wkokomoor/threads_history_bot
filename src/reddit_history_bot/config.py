import os
from typing import Any, Dict, List
import yaml


def load_account_yaml(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data


def load_all_accounts(dir_path: str) -> List[Dict[str, Any]]:
    accounts = []
    for fn in os.listdir(dir_path):
        if fn.endswith(".yaml") or fn.endswith(".yml"):
            full = os.path.join(dir_path, fn)
            accounts.append(load_account_yaml(full))
    return accounts
