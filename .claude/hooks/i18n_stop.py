"""Stop hook：Claude 做完一輪工作時，檢查介面文字有沒有漏套 PR.t / tr 或缺英文。

有問題時以退出碼 2 回報，讓 Claude 接著修；修過一次還沒好就放行，不會無限循環。
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

try:
    data = json.load(sys.stdin)
except Exception:
    data = {}
if data.get("stop_hook_active"):
    sys.exit(0)

result = subprocess.run(
    [sys.executable, str(ROOT / "scripts" / "i18n_check.py")],
    cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
)
if result.returncode == 1:
    lines = [l for l in result.stdout.splitlines() if not l.startswith("用不到的英文")]
    print("介面文字檢查沒過（scripts/i18n_check.py），請修好：\n" + "\n".join(lines[-40:]), file=sys.stderr)
    sys.exit(2)
sys.exit(0)
