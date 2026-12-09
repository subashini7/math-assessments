// Run a SQL file against the Supabase database, for a script too large for the
// dashboard's SQL Editor (such as a student's supabase_import.sql).
//
//     node supabase/run_sql.mjs students/student1/supabase_import.sql
//
// Connects with SUPABASE_DB_URL from math-assessments/.env (its password encoded
// by db_url.py), runs the whole file as one request, and prints the database's
// notices. The import scripts are one transaction: all or nothing.
import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import pg from "pg";

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = join(HERE, "..");
for (const line of readFileSync(join(ROOT, ".env"), "utf8").split("\n")) {
  const m = line.match(/^\s*([A-Z_]+)\s*=\s*"?([^"]*)"?\s*$/);
  if (m && !process.env[m[1]]) process.env[m[1]] = m[2];
}
const file = process.argv[2];
if (!file) { console.error("usage: node supabase/run_sql.mjs <file.sql>"); process.exit(2); }
const url = execFileSync("python3", [join(HERE, "db_url.py")], { encoding: "utf8", env: process.env }).trim();
const client = new pg.Client({ connectionString: url, ssl: { rejectUnauthorized: false } });
client.on("notice", (n) => console.log("notice:", n.message));
await client.connect();
try {
  await client.query(readFileSync(resolve(file), "utf8"));
  console.log("done");
} catch (e) {
  console.error("failed, nothing was changed:", e.message);
  process.exitCode = 1;
} finally {
  await client.end();
}
