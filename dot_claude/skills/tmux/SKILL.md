---
name: tmux
description: tmuxでshell・長時間process・codex等のTUIを起動し、入力・開始確認・完了待ち・出力読み・後片付けをする手順。tmuxを使う前、codexへレビューや作業を頼む前に必ず読む。
---

# tmux

## session

- cmdを`new-session`へ直接渡すな。`tmux new-session -d 'cmd'`はcmd終了でwindowが閉じ、sessionが消え、最後のsessionならserverも終わる(socketだけ残り"no server running")。
- `tmux new-session -d -s NAME -c DIR`でshellだけ起こし、`tmux send-keys -t NAME 'cmd' Enter`で流す。cmdが死んでもsessionは残り、`tmux capture-pane -p -t NAME`で出力を読める。
- `new-session`は同期。exit 0ならsessionは存在する。待機ループは不要。
- 生存判定は`tmux has-session -t NAME`のexit code。`tmux ls`をparseしない。不在は「開始前」でなく「終了済みか起動失敗」。
- serverは最初のclientのenvを全sessionに配る。mise配下のbinはPATH不備で即死しうる。
- 既存sessionは触らない。名前は作業ごとに付ける。使い終わったら`tmux kill-session -t NAME`。

## TUIへの入力(codex等)

本文と同時に送ったEnterはpaste扱いで改行になり、送信されない。

1. 起動: `tmux send-keys -t NAME 'codex' Enter`。`capture-pane`に入力欄(codexなら`Ask Codex`)が出るまで待つ。
2. 依頼文はscratchpadのfileに書き、本文は短く: `tmux send-keys -t NAME -l 'Read <絶対path> and follow it.'`
3. **別の呼び出しで**`tmux send-keys -t NAME Enter`。
4. `capture-pane`で実行開始の印(codexなら`Working (`)を見る。**無ければ送信されていない**。Enterを送り直し、もう一度見る。
5. 印を見てから完了待ちに入る。見ずに待つな。

## 完了待ち

- 1本ならMonitor: `until ! tmux capture-pane -p -t NAME | grep -qE "Working \(|esc to interrupt"; do sleep 15; done; echo done`
- 完了は実行中の印が消えたことで判定する。`Worked for`は出ない版があり、同じsessionの前turnの`Worked for`も画面に残るので、それだけを待つと終わったturnを見落とすか、終わっていないturnを完了と取る。
- 「途中」と報告する前に`capture-pane`で画面を直接読む。
- 複数本や長時間はこのskillの`watch.sh <session>...`。質問待ち・turn終了・圧縮・停止・session終了を1行ずつ出す。
- 完了後、`tmux capture-pane -p -t NAME -S -200 | grep -v '^\s*$' | tail -40`で結果を読む。

## 禁止

- `codex exec`は使うな。tmuxでTUIを使う。
