"""Print SUPABASE_DB_URL from the environment with its password percent-encoded, so
a password containing ?, @, / or # still parses. Used by the commands in README.md."""
import os, re, sys
from urllib.parse import quote

u = os.environ.get("SUPABASE_DB_URL", "")
m = re.match(r"^(postgres(?:ql)?://[^:/@]+:)(.*)(@[^@/]+:\d+/\w+.*)$", u)
if not m:
    sys.exit("SUPABASE_DB_URL is not postgresql://user:password@host:port/db")
print(m[1] + quote(m[2], safe="") + m[3])
