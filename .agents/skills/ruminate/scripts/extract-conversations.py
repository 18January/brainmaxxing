#!/usr/bin/env python3
"""Export Claude Code JSONL conversations and write balanced batch manifests.

Example: python3 extract-conversations.py ./project ./export --batches 5
Dates use local file modification times. Use a fresh output folder per run.
"""

import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path


def extract_messages(path: Path) -> list[str]:
    """Keep text blocks in order, skipping malformed records and tool output."""
    messages = []
    with path.open("rb") as source:
        for line in source:
            try:
                record = json.loads(line.decode("utf-8-sig"))
            except ValueError:
                continue
            if not isinstance(record, dict):
                continue

            role = record.get("type")
            if role == "user" and not record.get("isMeta"):
                limit = 3000
            elif role == "assistant":
                limit = 800
            else:
                continue

            message = record.get("message")
            if not isinstance(message, dict):
                continue
            content = message.get("content")
            if isinstance(content, str):
                texts = [content]
            elif isinstance(content, list):
                texts = [
                    block.get("text") for block in content
                    if isinstance(block, dict) and block.get("type") == "text"
                ]
            else:
                continue

            for text in texts:
                if not isinstance(text, str):
                    continue
