set -e
../../.venv/bin/python -c 'from content import *; Path("report.json").write_text(json.dumps(pages,ensure_ascii=False))'
~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 render.py
