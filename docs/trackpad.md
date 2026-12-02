# IdeaPad Slim 5 のトラックパッド復旧

Lenovo IdeaPad Slim 5 14AHP10 (`83HV`) の内蔵 ELAN `ELAN06FA:00 04F3:327E` が対象。Arch Linux と Hyprland で、指を滑らせてもカーソルが止まる、動き始めない、クリック挙動が不安定になる症状を扱う。

## 再初期化

`Super+Return` で端末を開く。機種が `83HV`、ドライバーが `i2c_hid_acpi` であることを確認する。

```sh
cat /sys/class/dmi/id/product_name
readlink -f /sys/bus/i2c/devices/i2c-ELAN06FA:00/driver
```

トラックパッドだけをドライバーから切り離して再接続する。数秒間だけパッドが使えなくなる。

```sh
sudo sh -ec '
  test -L /sys/bus/i2c/drivers/i2c_hid_acpi/i2c-ELAN06FA:00
  printf "%s\n" i2c-ELAN06FA:00 > /sys/bus/i2c/drivers/i2c_hid_acpi/unbind
  printf "%s\n" i2c-ELAN06FA:00 > /sys/bus/i2c/drivers/i2c_hid_acpi/bind
'
udevadm settle
hyprctl devices | rg 'elan06fa:00-04f3:327e-touchpad'
```

指1本で中央を滑らせ、タップと押し込みクリックを数回試す。再接続に失敗して `driver` リンクが消えている場合は、`bind` への書き込みだけを再実行し、`journalctl -k -b -g 'ELAN06FA|i2c_hid'` で確認する。

## 判明したこと

- 発生中のカーネル入力イベントに `ABS_MT_TRACKING_ID` の急な入れ替わりと座標の飛びがあり、libinput が移動を破棄していた。クリックの異常も再初期化で解消した。クリック単独の原因は未特定。 [libinput の座標飛びの解説](https://wayland.freedesktop.org/libinput/doc/latest/touchpad-jumping-cursors.html)
- `ABS_MT_TOOL_TYPE=2` と `palm detected (tool-palm)` も確認した。実機の HID レポートには接触の確信度を示す Confidence があり、`hid-multitouch` は Confidence が0の接触を手のひらとして渡す。 [Linux の Confidence の処理](https://github.com/gregkh/linux/blob/v7.3.6/drivers/hid/hid-multitouch.c#L1107)
- 2026-11-30 の起動では、Hyprland 起動（21:44:14 JST）後、初回のふた閉じ（21:44:22）より前に `Touch jump detected and discarded` が5回出た。初回の s2idle 復帰を経る前から異常があり、Stasshe は普段の使用中にも症状を確認している。この警告の出力上限は24時間に5件。
- 2026-12-02 21:19 JST に Linux `7.3.6-arch1-1`、libinput `1.32.0`、BIOS `Q4CN22WW` で復旧を確認。症状は AC 接続時とバッテリー駆動時の両方で続いた。起動ログに `forcing it to 100000` があり、ELAN 向けの I²C 100 kHz 修正は適用済み。 [Linux の I²C 速度修正](https://lkml.iu.edu/2501.3/01769.html)
- 再接続ではデバイスへの HID リセットと入力デバイスの再登録が走る。復旧結果だけでは、異常な HID 報告をパッドが送ったのか、カーネルの変換で異常が生まれたのかは区別できない。発生のきっかけも未特定。 [Linux I²C HID ドライバー](https://github.com/gregkh/linux/blob/v7.3.6/drivers/hid/i2c-hid/i2c-hid-core.c#L704)

## 再発時の採取

再初期化の前に発生時刻、直前の操作、AC の接続状態を記録する。Hyprland のログとカーネルのスリープ履歴を照合する。

```sh
date -Is
cat /sys/class/power_supply/ACAD/online
journalctl -k -b --no-pager -g 'PM: suspend|AMDI0010:00|ELAN06FA'
journalctl -b -u systemd-logind --no-pager -g 'Lid (closed|opened)'
rg -n 'ELAN06FA.*(Touch jump|rate limit)|lid: (suspending|resume) touchpad' \
  "$XDG_RUNTIME_DIR/hypr/$HYPRLAND_INSTANCE_SIGNATURE/hyprland.log"
```

その起動の入力ノードを解決し、名前が `ELAN06FA:00 04F3:327E Touchpad` であることを確認する。

```sh
event_node=$(readlink -f /dev/input/by-path/platform-AMDI0010:00-event-mouse)
cat "/sys/class/input/${event_node##*/}/device/name"
```

同じ端末でパッドだけを記録する。中央で指1本の移動、タップ、押し込みを順に行い、`Ctrl+C` で止める。 [libinput-record](https://man.archlinux.org/man/libinput-record.1.en)

```sh
trace=$(mktemp --tmpdir elan06fa.XXXXXX.yml)
sudo libinput record --with-hidraw --with-libinput -o "$trace" "$event_node"
```

HID レポート `0x54` の Contact Count、接触 ID、座標、Confidence と、同時刻の `ABS_MT_*` を比べる。HID にも異常があればパッドまたは I²C の段階まで絞れる。HID が正常で入力イベントだけ異常なら `hid-multitouch` の変換を追う。押し込みは HID の Button 1 と `BTN_LEFT` を、タップは Hyprland ログの `tap state` を確認する。

通常の感度は [機種別 Hyprland 設定](../dot_config/hypr/custom/general.lua) で `0.2`。入力中の無効化やスクロールは [共通設定](../dot_config/hypr/hyprland/general.lua) にある。
