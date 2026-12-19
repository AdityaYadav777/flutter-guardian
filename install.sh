#!/usr/bin/env bash
# Flutter Guardian installer for macOS and Linux.
# One-liner:
#   curl -fsSL https://raw.githubusercontent.com/AdityaYadav777/flutter-guardian/main/install.sh | bash

set -euo pipefail

REPO="AdityaYadav777/flutter-guardian"
ZIP_URL="https://github.com/${REPO}/archive/refs/heads/main.zip"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" && pwd)"

python_bin() {
  if command -v python3 >/dev/null 2>&1; then
    echo python3
  elif command -v python >/dev/null 2>&1; then
    echo python
  fi
}

PYTHON="$(python_bin || true)"

if [[ -n "${PYTHON}" && -f "${SCRIPT_DIR}/install.py" ]]; then
  exec "${PYTHON}" "${SCRIPT_DIR}/install.py" "$@"
fi

TMP="$(mktemp -d)"
cleanup() { rm -rf "${TMP}"; }
trap cleanup EXIT

echo "Downloading ${ZIP_URL}"
curl -fsSL "${ZIP_URL}" -o "${TMP}/skill.zip"
unzip -q "${TMP}/skill.zip" -d "${TMP}"
EXTRACTED="$(find "${TMP}" -maxdepth 1 -type d -name 'flutter-guardian-*' | head -n 1)"
if [[ -z "${EXTRACTED}" ]]; then
  echo "Downloaded archive did not contain flutter-guardian." >&2
  exit 1
fi

if [[ -n "${PYTHON}" && -f "${EXTRACTED}/install.py" ]]; then
  exec "${PYTHON}" "${EXTRACTED}/install.py" --source "${EXTRACTED}/skills/flutter-guardian" "$@"
fi

SKILL_SOURCE="${EXTRACTED}/skills/flutter-guardian"
DESTS=(
  "${HOME}/.agents/skills"
  "${HOME}/.cursor/skills"
  "${HOME}/.claude/skills"
  "${HOME}/.codex/skills"
  "${HOME}/.copilot/skills"
  "${HOME}/.gemini/skills"
  "${HOME}/.continue/skills"
  "${HOME}/.windsurf/skills"
  "${HOME}/.codeium/windsurf/skills"
  "${HOME}/.trae/skills"
  "${HOME}/.opencode/skills"
  "${HOME}/.config/opencode/skills"
)

echo "Python was not found. Copying the skill with the shell."
for root in "${DESTS[@]}"; do
  mkdir -p "${root}"
  rm -rf "${root}/flutter-guardian"
  cp -R "${SKILL_SOURCE}" "${root}/flutter-guardian"
  echo "Installed ${root}/flutter-guardian"
done

echo "Restart the IDE, then ask it to audit a Flutter project or run /audit-all."
