#!/bin/bash
# Founder Kit 0.2.0 for macOS. No sudo. No changes to system security settings.
set -euo pipefail
export PATH=/usr/bin:/bin:/usr/sbin:/sbin

die() { printf 'Founder Kit: %s\n' "$*" >&2; exit 1; }

work=''
mount=''
stage=''
mounted=0
cleanup() {
  if [[ "$mounted" = 1 ]]; then
    hdiutil detach "$mount" -quiet || { printf 'Eject manually: %s\n' "$mount" >&2; return; }
  fi
  if [[ -n "$work" && -d "$work" ]]; then
    rm -f "$work/Founder-Kit-0.2.0.dmg"
    rmdir "$mount" "$work" 2>/dev/null || true
  fi
  if [[ -n "$stage" && -d "$stage" ]]; then
    rmdir "$stage" 2>/dev/null || printf 'Installation files retained in %s\n' "$stage" >&2
  fi
}
info() { plutil -extract "$2" raw -o - "$1/Contents/Info.plist"; }
verify_app() {
  [[ -d "$1" && ! -L "$1" && -x "$1/Contents/MacOS/Founder Kit" ]] || die 'Invalid app bundle.'
  [[ "$(info "$1" CFBundleIdentifier)" = tech.eliew.FounderKit ]] || die 'Unexpected app identifier.'
  [[ "$(info "$1" CFBundleShortVersionString)" = 0.2.0 ]] || die 'Unexpected app version.'
  codesign --verify --strict --all-architectures "$1" || die 'Local signature check failed.'
}
install_founder_kit() {
  [[ "$(uname -s)" = Darwin ]] || die 'Requires macOS 14 or later.'
  [[ "$EUID" != 0 ]] || die 'Run as your regular user, without sudo.'
  local os dir target old backup dmg src hash
  os=$(sw_vers -productVersion)
  [[ "${os%%.*}" -ge 14 ]] || die 'Requires macOS 14 or later.'
  dir="$HOME/Applications"
  target="$dir/Founder Kit.app"
  [[ ! -L "$target" ]] || die "Refusing to replace a symlink at $target."
  old=''
  if [[ -e "$target" ]]; then
    [[ -d "$target" && "$(info "$target" CFBundleIdentifier)" = tech.eliew.FounderKit ]] || die "Unrelated item at $target. No changes made."
    old=$(info "$target" CFBundleShortVersionString)
    case "$old" in
      0.2.0) verify_app "$target"; printf 'Already installed: %s\n' "$target"; return 0 ;;
      0.1.0) ;;
      *) die "Existing version $old left unchanged." ;;
    esac
  fi
  if [[ -d "/Applications/Founder Kit.app" ]]; then
    printf '%s\n' 'The copy in /Applications will stay unchanged. Open the new copy from ~/Applications.'
  fi
  if pgrep -x 'Founder Kit' >/dev/null; then die 'Quit Founder Kit first, then run this command again.'; fi
  work=$(mktemp -d "${TMPDIR:-/tmp}/founder-kit.XXXXXXXX")
  mount="$work/volume"
  trap cleanup EXIT
  trap 'exit 1' INT TERM HUP
  mkdir "$mount"
  dmg="$work/Founder-Kit-0.2.0.dmg"
  hash='35f041afa7d4ebc0b07733cda1f99ca9cbe2e856e2ebae5766c650bd730eb68d'
  printf '%s\n' 'Downloading Founder Kit 0.2.0…'
  curl -q --proto '=https' --proto-redir '=https' -fLsS --retry 2 --connect-timeout 15 --max-time 180 \
    'https://raw.githubusercontent.com/ElieW-tech/founder-kit/main/downloads/Founder-Kit-0.2.0.dmg' -o "$dmg"
  [[ "$(shasum -a 256 < "$dmg" | awk '{print $1}')" = "$hash" ]] || die 'DMG checksum mismatch. Installation stopped.'
  hdiutil attach -readonly -nobrowse -mountpoint "$mount" "$dmg" -quiet
  mounted=1
  src="$mount/Founder Kit.app"
  verify_app "$src"
  mkdir -p "$dir"
  stage=$(mktemp -d "$dir/.founder-install.XXXXXXXX")
  ditto "$src" "$stage/Founder Kit.app"
  verify_app "$stage/Founder Kit.app"
  if [[ -n "$old" ]]; then
    backup="$stage/previous.app"
    mv "$target" "$backup"
  fi
  if [[ -e "$target" || -L "$target" ]] || ! mv -n "$stage/Founder Kit.app" "$target" || [[ -d "$stage/Founder Kit.app" ]]; then
    if [[ -n "$old" && ! -e "$target" && ! -L "$target" ]]; then mv "$backup" "$target"; fi
    die 'Could not install. Check the destination folder.'
  fi
  if [[ -n "$old" ]]; then printf 'Previous version saved at %s\n' "$backup"; stage=''; fi
  printf 'Installed Founder Kit 0.2.0 at %s\n' "$target"
  printf '%s\n' 'Open it from Finder or run: open "$HOME/Applications/Founder Kit.app"'
}

install_founder_kit
