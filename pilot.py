"""Build and check the fixed synthetic catalog candidate."""

import argparse
import hashlib
import json
from pathlib import Path
import re


CATALOG = Path("catalog.json")
BASELINE = {"count": 1, "items": ["default"]}
CANDIDATE = {"count": 2, "items": ["default", "sample"]}


def revision(issue):
    if issue["state"] != "open" or "pull_request" in issue:
        raise SystemExit("An open Issue is required")
    contents = {"title": issue["title"], "body": issue["body"]}
    encoded = json.dumps(contents, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("ascii")).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    digest = commands.add_parser("revision")
    digest.add_argument("issue", type=Path)
    apply_change = commands.add_parser("apply")
    apply_change.add_argument("issue", type=Path)
    apply_change.add_argument("approved_revision")
    commands.add_parser("check")
    args = parser.parse_args()

    if args.command == "revision":
        print(revision(json.loads(args.issue.read_text())))
    elif args.command == "apply":
        if not re.fullmatch(r"[0-9a-f]{64}", args.approved_revision):
            raise SystemExit("Invalid approved revision")
        if revision(json.loads(args.issue.read_text())) != args.approved_revision:
            raise SystemExit("Issue revision changed")
        if json.loads(CATALOG.read_text()) != BASELINE:
            raise SystemExit("Unexpected baseline catalog")
        CATALOG.write_text(json.dumps(CANDIDATE) + "\n")
    elif json.loads(CATALOG.read_text()) != CANDIDATE:
        raise SystemExit("AC-1 failed")
    else:
        print("AC-1 passed")


if __name__ == "__main__":
    main()
