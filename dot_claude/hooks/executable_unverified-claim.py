#!/usr/bin/env python3
"""Stop hook: send back a reply that asserts a state nobody looked at in this turn."""

import json
import re
import sys

# Assertions about state or necessity. Tune the wording here.
CLAIMS = re.compile(
    r"不要(?:です|。|$)"
    r"|(?:必要|作業|操作|変更|問題|影響)(?:は|も)?(?:ありません|無い|ない)(?!でした)"
    r"|(?:要り|いり)ません(?!でした)|要らない"
    r"|でき(?:ません(?!でした)|ない(?:です|。|$))"
    r"|(?<!では)(?<!じゃ)(?:ありません(?!でした)|(?:無い|ない)です)"
    r"|(?<!を)(?:入れ|通り)(?:ます|ません)(?!か|でした)"
)

# A sentence that admits doubt, or talks about Claude itself, is not such an assertion.
NOT_CLAIMS = re.compile(
    r"未確認|確認できてい|確認していま|確かめていま|分かりません|わかりません|断定"
    r"|かもしれ|と思|理由|意味|はずです|可能性|推測|[?？]$"
    r"|申し訳|すみません|言い訳|私の|私が|私は"
)

QUOTED = re.compile(r"```.*?(?:```|\Z)|「[^」]*」|^>.*$", re.DOTALL | re.MULTILINE)
SENTENCE_END = re.compile(r"(?<=[。？?])|\n")

# Tools that do not look at the real thing.
BLIND_TOOLS = {
    "AskUserQuestion", "CronCreate", "CronDelete", "Edit", "ExitPlanMode", "ListAgents",
    "NotebookEdit", "PushNotification", "ScheduleWakeup", "SendMessage", "Skill",
    "TaskStop", "TodoWrite", "ToolSearch", "Write",
}

MARKER = "[unverified-claim]"
REASON = (
    MARKER + " この回は何も調べずに「{claim}」と断定している。"
    "実物(設定画面・コード・実機など)を見て確かめてから、返事を書き直せ。"
    "確かめられないなら、未確認だと書き、何を見れば決まるかを書け。"
)


def find_claim(reply):
    text = QUOTED.sub("", reply).replace("**", "")
    for sentence in SENTENCE_END.split(text):
        sentence = sentence.strip()
        if CLAIMS.search(sentence) and not NOT_CLAIMS.search(sentence):
            return sentence
    return None


def should_pass(transcript_path):
    """Since the latest human message: was anything inspected, or a reply already sent back?"""
    with open(transcript_path, encoding="utf-8") as transcript:
        lines = transcript.readlines()
    for line in reversed(lines):
        entry = json.loads(line)
        if entry.get("type") == "user" and (entry.get("origin") or {}).get("kind") == "human":
            return False
        if entry.get("type") == "user" and entry.get("isMeta") and MARKER in line:
            return True
        if entry.get("type") != "assistant":
            continue
        for block in entry["message"]["content"]:
            if block["type"] == "tool_use" and block["name"] not in BLIND_TOOLS:
                return True
    raise ValueError("no human message in transcript")


def main():
    event = json.load(sys.stdin)
    if event.get("stop_hook_active"):
        return
    claim = find_claim(event["last_assistant_message"])
    if claim is None or should_pass(event["transcript_path"]):
        return
    reason = REASON.format(claim=claim[:80])
    print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # A broken hook must never hold up the work.
        print(f"unverified-claim: skipped: {error!r}", file=sys.stderr)
