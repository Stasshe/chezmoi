#!/usr/bin/env python3
"""Stop hook: send a reply back, once per human message, when it repeats a known failure.

- unverified: asserts a state although nothing was inspected in this turn
- pushed: asks for a git push that is already done
- english: answers a Japanese message in English
"""

import json
import os
import re
import subprocess
import sys

MARKER = "[reply-check]"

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

# Tools that do not look at the real thing.
BLIND_TOOLS = {
    "AskUserQuestion", "CronCreate", "CronDelete", "Edit", "ExitPlanMode", "ListAgents",
    "NotebookEdit", "PushNotification", "ScheduleWakeup", "SendMessage", "Skill",
    "TaskStop", "TodoWrite", "ToolSearch", "Write",
}

CODE_BLOCK = re.compile(r"```.*?(?:```|\Z)", re.DOTALL)
QUOTED = re.compile(r"「[^」]*」|^>.*$", re.MULTILINE)
SENTENCE_END = re.compile(r"(?<=[。？?])|\n")

PUSH_COMMAND = re.compile(
    r"^\s*(?:!\s*)?git (?:-C (?P<repo>\S+) )?push (?:-u )?origin (?P<branch>[^\s:-][^\s:]*)\s*$",
    re.MULTILINE,
)

# Steps that move the branch first, so the push is for commits it does not have yet.
MOVES_BRANCH = re.compile(r"git (?:-C \S+ )?(?:commit|merge)\b")

TAG = re.compile(r"<[^>]+>")
JAPANESE = re.compile(r"[ぁ-んァ-ヶ一-龠]")
ENGLISH_WORD = re.compile(r"[A-Za-z]{2,}")


def check_unverified(reply, turn):
    if turn["inspected"]:
        return None
    text = QUOTED.sub("", CODE_BLOCK.sub("", reply)).replace("**", "")
    for sentence in SENTENCE_END.split(text):
        sentence = sentence.strip()
        if CLAIMS.search(sentence) and not NOT_CLAIMS.search(sentence):
            return (
                f"この回は何も調べずに「{sentence[:80]}」と断定している。"
                "今toolを使い、実物(設定画面・コード・関係する他repoのdocsなど)を見て確かめろ。"
                "「未確認」と書いてよいのは、探しても見られなかった時だけ。"
                "返事は元より短く、聞かれた事の答えだけを書け。"
            )
    return None


def commit_of(repo, ref):
    command = ["git", "-C", repo, "rev-parse", "--verify", "--quiet", ref]
    return subprocess.run(command, capture_output=True, text=True).stdout


def check_pushed(reply, turn):
    if MOVES_BRANCH.search(reply):
        return None
    for command in PUSH_COMMAND.finditer(reply):
        branch = command["branch"]
        repo = os.path.expanduser(command["repo"] or turn["cwd"])
        commit = commit_of(repo, f"refs/heads/{branch}")
        if commit and commit == commit_of(repo, f"refs/remotes/origin/{branch}"):
            return (
                f"{branch}のpushを頼んでいるが、最新のcommitまで既にpush済み。"
                "頼むのをやめ、pushの後にやる作業へ進め。"
            )
    return None


def check_english(reply, turn):
    reply = CODE_BLOCK.sub("", reply)
    if JAPANESE.search(reply) or len(ENGLISH_WORD.findall(reply)) < 6:
        return None
    request = TAG.sub("", turn["request"])
    wrote_english = not JAPANESE.search(request) and len(ENGLISH_WORD.findall(request)) >= 4
    if wrote_english or re.search(r"英語|英文|英訳", request):
        return None
    return "返事が英語になっている。同じ内容を日本語で書き直せ。"


CHECKS = (check_unverified, check_pushed, check_english)


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(block["text"] for block in content if block["type"] == "text")


def read_turn(transcript_path):
    """What happened since the latest human prompt. A message typed while Claude works belongs to that turn."""
    with open(transcript_path, encoding="utf-8") as transcript:
        lines = transcript.readlines()
    turn = {"inspected": False, "sent_back": False}
    for line in reversed(lines):
        entry = json.loads(line)
        if entry.get("type") == "user" and (entry.get("origin") or {}).get("kind") == "human":
            turn["request"] = text_of(entry["message"]["content"])
            return turn
        if entry.get("type") == "user" and entry.get("isMeta") and MARKER in line:
            turn["sent_back"] = True
        if entry.get("type") == "assistant":
            for block in entry["message"]["content"]:
                if block["type"] == "tool_use" and block["name"] not in BLIND_TOOLS:
                    turn["inspected"] = True
    raise ValueError("no human prompt in transcript")


def main():
    event = json.load(sys.stdin)
    if event.get("stop_hook_active"):
        return
    turn = read_turn(event["transcript_path"])
    if turn["sent_back"]:
        return
    turn["cwd"] = event["cwd"]
    reply = event["last_assistant_message"]
    problems = [problem for check in CHECKS if (problem := check(reply, turn))]
    if problems:
        reason = f"{MARKER} " + "\n".join(problems)
        print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:  # A broken hook must never hold up the work.
        print(f"reply-check: skipped: {error!r}", file=sys.stderr)
