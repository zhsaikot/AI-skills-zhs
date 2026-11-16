#!/usr/bin/env bash
# AI Skills Installer for Antigravity / Gemini CLI (Linux / macOS)

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE_DIR="$SCRIPT_DIR/skills"

if [ ! -d "$SOURCE_DIR" ]; then
  echo "Error: Source skills directory not found at $SOURCE_DIR"
  exit 1
fi

TARGET_DIR=""
SCOPE_NAME=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --local)
      TARGET_DIR="$(pwd)/.agents/skills"
      SCOPE_NAME="Current Workspace ($TARGET_DIR)"
      shift
      ;;
    --target)
      TARGET_DIR="$2/.agents/skills"
      SCOPE_NAME="Custom Project ($TARGET_DIR)"
      shift 2
      ;;
    *)
      echo "Unknown option: $1"
      exit 1
      ;;
  esac
done

if [ -z "$TARGET_DIR" ]; then
  TARGET_DIR="$HOME/.gemini/config/skills"
  SCOPE_NAME="Global Config ($TARGET_DIR)"
fi

echo ""
echo "========================================================"
echo "    AI Skills Installer for Antigravity / Gemini CLI"
echo "========================================================"
echo "Target Scope : $SCOPE_NAME"
echo "Source Path  : $SOURCE_DIR"
echo ""

mkdir -p "$TARGET_DIR"

for skill in "$SOURCE_DIR"/*/; do
  skill_name="$(basename "$skill")"
  printf " -> Installing skill: %s..." "$skill_name"
  cp -r "$skill" "$TARGET_DIR/$skill_name"
  echo " [OK]"
done

echo ""
echo "========================================================"
echo " [V] All skills installed successfully!"
echo "========================================================"
echo "You can now use these skills directly in Antigravity or Gemini CLI."
echo ""
