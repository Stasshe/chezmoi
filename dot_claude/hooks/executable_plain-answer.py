#!/usr/bin/env python3
"""UserPromptSubmit hook: when Stasshe says the last reply made no sense, ask for a plain answer."""

import json
import re
import sys

LOST = re.compile(
    r"つまり[?？]|(?:なん|何)の話[?？]|(?:いみ|意味)が?(?:わから|分から)|わけ(?:わから|分から)"
    r"|(?:なに|何)が?(?:いい|言い)たい|どういうこと[?？]|よく(?:わから|分から)んかった"
)
# Background tasks and subagents also arrive as prompts, marked only by these tags.
NOT_TYPED = re.compile(
    r"<(pasted_content|task-notification|agent-message)\b.*?</\1[^>]*>|```.*?```", re.DOTALL
)

NOTE = (
    "Stassheには直前の返事が伝わっていない。結論を1文、具体例を1つで答える。"
    "聞かれた事だけに答え、新しい提案や許可願いは足さない。"
    "Stassheが今すぐやる事が残っている時だけ、それを1行で足す。"
)


def main():
    prompt = json.load(sys.stdin)["prompt"]
    if LOST.search(NOT_TYPED.sub("", prompt)):
        print(NOTE)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # A broken hook must never hold up the work.
        print(f"plain-answer: skipped: {error!r}", file=sys.stderr)
