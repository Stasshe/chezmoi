#!/usr/bin/env bash
set -euo pipefail

pam_config=/etc/pam.d/greetd
if [ ! -r "$pam_config" ] || [ ! -r /usr/lib/security/pam_gnome_keyring.so ]; then
  printf '%s\n' 'Install greetd and gnome-keyring with Saya before configuring PAM.' >&2
  exit 1
fi

auth_include='^[[:blank:]]*auth[[:blank:]]+include[[:blank:]]+system-local-login([[:blank:]]|$)'
keyring_module='[[:blank:]]+[^[:blank:]]+[[:blank:]]+pam_gnome_keyring\.so'
auth_keyring="^[[:blank:]]*-?auth$keyring_module"
session_keyring="^[[:blank:]]*-?session$keyring_module"
edits=()

if ! grep -Eq "$auth_keyring([[:blank:]]|$)" "$pam_config"; then
  if ! grep -Eq "$auth_include" "$pam_config"; then
    printf '%s\n' 'The greetd PAM configuration does not include system-local-login for authentication.' >&2
    exit 1
  fi
  edits+=(-e "/$auth_include/a auth       optional     pam_gnome_keyring.so")
fi

if ! grep -Eq "${session_keyring}[[:blank:]]+([^[:blank:]#]+[[:blank:]]+)*auto_start([[:blank:]]|$)" "$pam_config"; then
  if grep -Eq "$session_keyring([[:blank:]]|$)" "$pam_config"; then
    edits+=(-e "s/($session_keyring)([[:blank:]]|$)/\1 auto_start\2/")
  else
    edits+=(-e "\$a session    optional     pam_gnome_keyring.so auto_start")
  fi
fi

if ((${#edits[@]})); then
  sed -Ei "${edits[@]}" "$pam_config"
fi
