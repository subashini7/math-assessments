"""Write config.js from math-assessments/.env: the project URL and the publishable
key, which a browser is meant to see. Never the secret key.

    python3 make_config.py [path to .env]     # default ../.env (math-assessments/.env)
"""
import re, sys
from pathlib import Path

env = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "../.env")
vals = {}
for line in env.read_text().splitlines():
    m = re.match(r'^\s*([A-Z_]+)\s*=\s*"?([^"]*)"?\s*$', line)
    if m:
        vals[m[1]] = m[2]
url, key = vals.get("SUPABASE_URL"), vals.get("SUPABASE_PUBLISHABLE_KEY")
if not url or not key or not key.startswith("sb_publishable_"):
    sys.exit("SUPABASE_URL and a publishable key (sb_publishable_...) are needed in .env")
(Path(__file__).parent / "config.js").write_text(
    "// Written by make_config.py. The publishable key is the one a browser may see;\n"
    "// the database's access rules decide what it can reach.\n"
    f'export const SUPABASE_URL = "{url}";\nexport const SUPABASE_PUBLISHABLE_KEY = "{key}";\n')
print("wrote config.js")
