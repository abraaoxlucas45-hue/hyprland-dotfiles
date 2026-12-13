import html
import json
import subprocess

try:
    result = subprocess.run(["checkupdates"], capture_output=True, text=True, timeout=120)
    if result.returncode not in (0, 2):
        raise RuntimeError
    packages = result.stdout.strip().splitlines()
    count = len(packages)
    tip = ["Atualizações do pacman"] + packages[:15]
    if count > 15:
        tip.append(f"… e mais {count - 15}")
    data = {"text": f"  {count}" if count else "", "tooltip": html.escape("\n".join(tip))}
except (OSError, RuntimeError, subprocess.TimeoutExpired):
    data = {"text": "  ?", "tooltip": "Falha ao consultar o pacman. Clique para tentar de novo."}
print(json.dumps(data, ensure_ascii=False))
