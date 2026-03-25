"""CLI entry point: install the home-assistant Claude Code skill."""

import shutil
from pathlib import Path


def main():
    dest_dir = Path.home() / ".claude" / "skills" / "home-assistant"
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "SKILL.md"

    src_dir = Path(__file__).parent / "skills" / "home-assistant"
    if not (src_dir / "SKILL.md").exists():
        print(f"Error: bundled skill not found at {src_dir}")
        raise SystemExit(1)

    for name in ("SKILL.md", "docs.md"):
        src = src_dir / name
        if src.exists():
            shutil.copy(src, dest_dir / name)

    print(f"Installed: {dest}")
    print()
    print("Set your Home Assistant connection in ~/.claude/settings.json:")
    print()
    print('  {')
    print('    "env": {')
    print('      "HA_URL": "http://homeassistant.local:8123",')
    print('      "HA_TOKEN": "your-long-lived-access-token"')
    print('    }')
    print('  }')
    print()
    print("Generate a token at: Home Assistant → Profile → Long-Lived Access Tokens")


if __name__ == "__main__":
    main()
