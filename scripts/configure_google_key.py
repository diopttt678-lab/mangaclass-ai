#!/usr/bin/env python3

import getpass
from pathlib import Path


def main() -> int:
    api_key = getpass.getpass("Nouvelle clé GEMINI_API_KEY (saisie masquée) : ").strip()
    if not api_key:
        print("Aucune clé saisie.")
        return 2

    project_root = Path(__file__).resolve().parents[1]
    env_path = project_root / ".env"

    lines = env_path.read_text(encoding="utf-8").splitlines() if env_path.exists() else []
    updated = []
    replaced = False
    for line in lines:
        if line.strip().startswith("GEMINI_API_KEY="):
            updated.append(f"GEMINI_API_KEY={api_key}")
            replaced = True
        else:
            updated.append(line)
    if not replaced:
        updated.append(f"GEMINI_API_KEY={api_key}")

    env_path.write_text("\n".join(updated) + "\n", encoding="utf-8")
    env_path.chmod(0o600)
    print(f"Clé enregistrée localement dans {env_path} (permissions 600).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
