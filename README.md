Set up the SSH key as described in [GH.md](./GH.md), then run:

```bash
mkdir -p ~/.local/share/
git clone git@github.com:Stasshe/chezmoi.git ~/.local/share/chezmoi
cd ~/.local/share/chezmoi
./setups.sh
```

The setup configures the Docker APT repository on Ubuntu, installs mise and
chezmoi, applies the managed files, installs the configured Saya packages,
installs the configured mise tools, and configures the desktop session.
Codex CLI is installed separately with the official standalone installer; it is
not managed by mise.
On Arch, Saya removes Tailscale while retaining OpenSSH, and keeps Flatpak,
Obsidian, and Zellij uninstalled.
The pwndbg integration is configured on Arch only; Ubuntu uses plain GDB.
Saya installs `iw` on Arch. Run `iw dev` to list wireless interfaces.
Docker bridge networks use dedicated `192.168.223.0/24`–`192.168.255.0/24`
address space to avoid taking routes for LAN and overlay-network services.
In lazydocker, select a Compose-managed container and run
`c` > `Delete Compose project resources` to remove that project's containers,
images, volumes, and networks together.

Lazygit's `4 Commits` panel follows the checked-out branch. To inspect remote-only
and local-only commits, select the branch in `3 Local branches`, press `u`, and
choose `View divergence from upstream`. The commit panel shows `Remote` and
`Local` sections for that branch and its upstream; press `Esc` to return.

To push a branch without checking it out, select it in `3 Local branches`, press
`Enter` to list its commits, `Enter` again to list a commit's files, and `Enter`
once more to confirm the push to `origin`. The target is always the branch
selected in `3 Local branches`, including when the file list was opened from
`4 Commits`.

Files retired from chezmoi are listed explicitly in
`run_once_before_cleanup.sh.tmpl`. Chezmoi reruns the cleanup when its rendered
content changes; paths absent from the list are never removed.

The repository supports Arch Linux with Hyprland and Ubuntu with GNOME.
`setups.sh` installs the common managed configuration and tools; it does not
install Hyprland. Ubuntu remains GNOME-only. Japanese input uses IBus + Mozc on
Ubuntu and Fcitx5 + Mozc on Arch. On Arch, run `keyboard-layout us` or
`keyboard-layout jis` to switch the keyboard layout. The selection and Fcitx5
profile are machine-local and are not managed by chezmoi. Caps Lock or
`Ctrl+Space` toggles Japanese input without enabling caps. Fcitx5 keyboard
completion hints and their toggle shortcuts are disabled. Ubuntu uses the JIS
(`jp`) layout. On Arch, the physical Menu key between right `Alt` and `Ctrl`
types `` ` `` or `~`; Caps Lock remains the Menu-key input toggle. GNOME
uses the standard Mozc engine; its direct and hiragana modes are switched
internally with the JIS Hankaku/Zenkaku key. Sign out and back in after setup
before using the IME. On Hyprland, Chrome uses native Wayland and its
text-input-v3 integration for Fcitx5. Chezmoi applies common files plus the
matching desktop configuration; it excludes Arch/Hyprland files on Ubuntu and
Ubuntu/GNOME files on Arch or WSL. Ubuntu GNOME uses Ghostty, opened with
`Super+Enter`, which always starts zsh and closes without confirmation; Arch
Hyprland uses Kitty.

Windows側へ`win32yank`を入れる。Neovimの通常yankはこれを通してWindows clipboardへ
送られる。`dd`はWindows clipboardを更新しない。

```powershell
winget install -e --id equalsraf.win32yank
wsl --set-default Ubuntu
```

zshでは`h`を先頭につけると、端末表示用に整形された出力を`clip.exe`へ送れる。

```bash
h ls -la
```

Codex runs without approval prompts. Its command policy blocks `git push`; run
pushes yourself when needed. Subagents allow up to 15 concurrent threads and two
levels below the primary agent (children and grandchildren).

## C development

For C development, Neovim uses the C Tree-sitter parser. GCC compiles programs,
and GDB runs in Neovim's terminal for interactive debugging. Saya manages GDB
and C library manuals. See the
[Neovim C workflow](dot_config/nvim/README.md#c-development)
for installation, build commands, and key bindings.

## Local Ollama on Arch

```bash
saya install ollama ollama-vulkan
chezmoi apply ~/.config/systemd/user/ollama.service
systemctl --user daemon-reload
systemctl --user enable --now ollama.service
ollama run qwen3.5:4b --think=false
```

The user service starts at login, listens on `127.0.0.1:11434`, and enables
Vulkan inference on integrated GPUs such as the Radeon 780M. Models are stored
in `~/.ollama/models`.

## Hyprland

On Arch, install the complete Hyprland session explicitly when needed:

```bash
./setups.sh
./init/hypr.sh
```

Saya installs Hyprland, native Wayland Noctalia v5, Noctalia Greeter, the
Wayland portals, Kitty, Fcitx5, and supporting
services. Noctalia is the only desktop shell and owns the bar, notifications,
launcher, settings, wallpaper, clipboard history, lock screen, idle actions,
screenshots, and session menu. Quickshell and the old standalone shell
components are not used. The bar groups running application icons by workspace;
each connected monitor contributes ten persistent workspaces. When a monitor is
disconnected, windows in its removed range return to the matching workspace in
1–10, such as 13 to 3 and 20 to 10. Unfocused windows use reduced opacity.
The monitor order is independent of the layout saved by Display Settings. Run
`workspace-order`, move rows with `J`/`K`, then press `s`; the first row receives
1–10, the second 11–20, and the third 21–30. The TUI identifies external
monitors by serial number and retains disconnected monitors in the saved order.
The order is stored locally in `~/.config/hypr/custom/workspace-order.conf`,
outside chezmoi and Git. Until an order is saved, connected monitors are ordered
by their display positions.
The built-in `eDP-1` panel uses 10-bit color by default. Hyprland loads the
layout saved by Display Settings (`nwg-displays`) after the default monitor rules.
Stasshe's home desk layout is fixed in `hyprland/home.lua`: while the home
Philips 27E1N2600A (matched by serial) is connected, it sits at the origin with
`eDP-1` below it, overriding Display Settings. Plugging or unplugging
that monitor reloads the config.
The center clock shows `MM/DD (weekday) HH:MM` in 24-hour time. Claude
Companion sits to its left and reports Claude Code lifecycle state. The adjacent
AI usage widget shows the current Codex and Claude plan-window utilization and
refreshes every five minutes or when clicked; reset times and provider errors
remain in its tooltip, with reset times shown in Tokyo time.
The widget adds `~/.local/bin` to its command's `PATH` before running through
mise, so it can find Codex even when the desktop session has a minimal `PATH`.
The media player sits to the clock's right with additional
separation from the status widgets.
The official Wallhaven plugin provides tag search, filters, thumbnail browsing,
and downloads into `~/Pictures/Wallpapers`; the bar wallpaper button and
`Ctrl+Super+T` open its browser.

`init/hypr.sh` configures Noctalia Greeter under greetd and schedules it to
replace SDDM on the next reboot. Password login through greetd unlocks the GNOME
`login` keyring when it uses the same password as the account. Applications
such as GitHub CLI can then access their saved credentials. The greeter and
Hyprland session use Wayland with a US-layout greeter and a machine-local US/JIS
session layout. Native Wayland backends are selected for Chrome, Electron, GTK,
Firefox, Qt, and SDL before their X11 fallbacks. XWayland use remains limited to
applications without a reliable native Wayland path.

`init/hypr.sh` also installs a udev rule that disables USB autosuspend for the
internal MediaTek Bluetooth adapter (`0489:e0cd`).
It configures systemd-logind to suspend when the laptop lid closes, including
while connected to a dock or an external monitor. The setting takes effect
after the next boot or after `sudo systemctl reload systemd-logind.service`.

On Arch, run `init/virtualization.sh` separately to enable libvirt socket
activation, prepare its default autostarted NAT network, and download and
verify the Kali QEMU image. The verified image is extracted into libvirt's
system storage pool without overwriting an existing VM disk on later runs.

Before removing the old dependency groups, mark the replacement desktop
packages as explicit:

```bash
saya install -y \
  accountsservice \
  bibata-cursor-theme \
  bluez \
  brightnessctl \
  fcitx5 \
  fcitx5-mozc \
  fcitx5-qt \
  gnome-keyring \
  hyprland \
  kitty \
  loupe \
  nautilus \
  networkmanager \
  noctalia-git \
  noctalia-greeter \
  noto-fonts \
  noto-fonts-cjk \
  pavucontrol \
  pipewire-pulse \
  ttf-jetbrains-mono-nerd \
  upower \
  wl-clipboard \
  wireplumber \
  xdg-desktop-portal-gtk \
  xdg-desktop-portal-hyprland \
  -- --asexplicit
```

After the first successful Noctalia login, remove the old shell and KDE stack
through Saya:

```bash
for package in \
  illogical-impulse-audio \
  illogical-impulse-backlight \
  illogical-impulse-basic \
  illogical-impulse-bibata-modern-classic-bin \
  illogical-impulse-fonts-themes \
  illogical-impulse-hyprland \
  illogical-impulse-kde \
  illogical-impulse-microtex-git \
  illogical-impulse-microtex-git-debug \
  illogical-impulse-portal \
  illogical-impulse-python \
  illogical-impulse-quickshell-git \
  illogical-impulse-screencapture \
  illogical-impulse-toolkit \
  illogical-impulse-widgets \
  fcitx5-configtool \
  gwenview \
  hyprlauncher \
  hyprpolkitagent \
  hyprshutdown \
  kwallet-pam \
  kwalletmanager \
  network-manager-applet \
  plasma-browser-integration \
  sddm
do
  saya uninstall "$package"
done
```

Key shortcuts:
`Super+Return` (terminal), `Super+Q` (close window), `Super+F` (fullscreen),
`Super+D` (maximize), `Super+Alt+Space` (float/tile toggle), `Super+H/J/K/L`
(focus a window), `Ctrl+Super+H/J/K/L` or `Ctrl+Super+Arrow` (focus a workspace by
relative position without wrapping at 1–10), `Super+Alt+H/L`
(send a window to the adjacent workspace), `Ctrl+Alt+H/J/K/L` (move a window
left/down/up/right), `Alt+H/J/K/L` (send Left/Down/Up/Right to the focused
application), `Alt+G`/`Alt+;` (send Home/End to the focused application),
`Caps Lock` or `Ctrl+Space` (toggle Japanese input),
`Super+Shift+L` (sleep),
`Super+Shift+S` (region screenshot),
`Print` (fullscreen screenshot), `Super+V` (clipboard history), `Super+N`
(control center), `Ctrl+Alt+Delete` (session menu), `Ctrl+Super+T`
(Wallhaven search), `Super+E` (Nautilus), `Super+W` (browser), `Super+I` (Noctalia
settings), and releasing either `Super` key on its own to open the launcher.
Using `Super` in a shortcut such as `Super+Return` leaves the launcher closed.

For intermittent ELAN trackpad freezes and clicks on the IdeaPad Slim 5, see
the [trackpad recovery runbook](docs/trackpad.md).

Click the OCR scan icon next to the clipboard icon in the Noctalia bar and drag
over the text to copy it. The OCR recognizes English locally.
On an existing setup, install its dependencies with
`saya install slurp tesseract tesseract-data-eng`.
If Noctalia was already running, toggle OCR off and back on under Settings →
Plugins after installing the packages.

Open a new WSL session after setup so the Docker group membership takes effect.

On Ubuntu GNOME, setup also applies the managed dark desktop, persistent left dock,
four fixed workspaces, icon theme, typography, wallpaper, and CPU and memory usage
in the top panel.
`Super+Shift+S` opens Flameshot and copies the selected area to the clipboard.

## iPhone file access

Apply the chezmoi configuration so Saya knows about Samba, then run the share
setup and enter a dedicated SMB password when prompted:

```bash
chezmoi apply
./init/samba.sh
```

On the iPhone, open **Files → Browse → … → Connect to Server**, enter
`smb://<computer-ip>`, sign in as the Linux user with that SMB password, then
select **Documents**. The iPhone and computer must be on the same local network.

## Release

Run the **Release** workflow from the default branch and select `patch`, `minor`,
or `major`. The workflow updates `VERSION`, commits and tags the version, and
creates a GitHub release with generated notes.



```powershell
wsl --set-default Ubuntu
```

```powershell
winget install -e --id equalsraf.win32yank
```




管理者で実行
```powershell
$current = [Environment]::GetEnvironmentVariable("WSLENV", "Machine")
$items = @($current -split ":" | Where-Object { $_ })

foreach ($item in @("SSH_CONNECTION/u", "SSH_CLIENT/u", "SSH_TTY/u")) {
  if ($items -notcontains $item) {
    $items += $item
  }
}

[Environment]::SetEnvironmentVariable(
  "WSLENV",
  ($items -join ":"),
  "Machine"
)

Restart-Service sshd
```

```json
{
  "commandline": "wsl.exe -d Ubuntu --cd ~ --exec zsh -i",
  "guid": "{c45b8388-031c-5783-bcb8-06ec821d49c2}", // This is a randomly generated GUID. You can generate a new one using `New-Guid` in PowerShell.
  "hidden": false,
  "name": "Ubuntu zsh"
}
```
