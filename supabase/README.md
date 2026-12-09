# The app's database

The tables, who may see and change each row, and a test that two families cannot
reach each other's data. Step 7 of Plan.md.

| Path | What it is |
|---|---|
| `migrations/20261208000000_tables.sql` | Families, children, sheets, questions, papers, answers, the daily-limit log, and the rules: a parent sees and changes only their own family's rows; only the server marks. |
| `migrations/20261208000100_photos.sql` | The private `photos` bucket: each family reads and writes only its own folder. |
| `tests/privacy.mjs` | Signs in as each parent of two families and tries every way of reaching the other's data. Runs on its own, with no Supabase project: `npm install && npm test`. |
| `tests/privacy_live.mjs` | The same against the real project, through its API: `npm run test:live`. |
| `db_url.py` | Prints `SUPABASE_DB_URL` with its password percent-encoded. |
| `backup.mjs` | Exports every family's records to one file, and restores them (see Backups). |
| `tests/backup_live.mjs` | Export, lose, restore, compare, against the real project: `npm run test:backup`. |
| `scheduled_backup.sh`, `install_backup_schedule.sh` | The weekly backup on this Mac, and its installer. |

## What is stored about a child

A nickname of up to 30 characters and a level. Nothing else. Photos are deleted by
the server once a paper is marked.

## Who can do what

| | A parent | The server | Signed out |
|---|---|---|---|
| See their family's children, sheets, papers, answers | yes | yes | no |
| See another family's | **no** | yes | no |
| Add, rename, delete their children | yes | yes | no |
| Make a sheet, upload a photo | yes | yes | no |
| Say what a held answer really says, or that a question is confusing | yes | yes | no |
| Mark an answer right or wrong, write a diagnosis | **no** | yes | no |
| Delete their whole family | yes | yes | no |

## Setting up the Supabase project

1. Sign up at [supabase.com](https://supabase.com) and create an organization on
   the **Free** plan.
2. **New project.** Name: `math-sheets` (any name works). Database password: let
   it generate one and save it in your password manager. Region: the one nearest
   you. Keep the Data API on.
3. Put four values in `math-assessments/.env`, the file that already holds the
   Anthropic key. It is ignored by git, and the repository is public, so the keys
   must never go anywhere else, including chat:

   ```
   SUPABASE_URL=https://<project ref>.supabase.co
   SUPABASE_PUBLISHABLE_KEY=sb_publishable_...
   SUPABASE_SECRET_KEY=sb_secret_...
   SUPABASE_DB_URL=postgresql://postgres.<project ref>:<database password>@<host>:5432/postgres
   ```

   - **URL and keys:** Project Settings → API Keys. The publishable key is the
     one a browser may see. The secret key bypasses every rule above: it is for
     the server and for setting up.
   - **Database URL:** the **Connect** button at the top of the dashboard →
     **Session pooler** connection string, with your database password put in
     place of `[YOUR-PASSWORD]`.

That is all that is needed from the dashboard. Database settings, including
**Reset database password**, are under **Database → Settings** in the main
sidebar, not under Project Settings. A password of letters and digits only avoids
trouble in the URL; `db_url.py` percent-encodes one that has `?`, `@` or `/`.

From `math-assessments/`, with those in `.env`:

- **Apply new migrations:**
  ```
  bash -c 'set -a; source .env; set +a; npx supabase@3.3.0 db push --db-url "$(python3 supabase/db_url.py)"'
  ```
  The tool asks for confirmation before changing the hosted database; add `--dry-run`
  first to see what it would apply.
- **Privacy checks against the real project:** `cd supabase && npm run test:live`.
  It creates three test parents with the secret key, signs each in, repeats the
  checks through the same API a browser uses (65 checks, photos included), and
  deletes the test parents and all their data afterwards, even when a check fails.

## Backups

The free plan keeps no backups, so `backup.mjs` is the backup.

- `node backup.mjs export <file>`: every row of the app's tables, and each parent's
  email. Not photos (deleted once marked) or passwords (Supabase does not give them out).
- `node backup.mjs restore <file>`: puts the rows back with their ids and dates. A
  parent whose account is gone, in a new project say, gets a new account with the
  same email and signs in by resetting their password. Restore refuses to run if
  any family in the file already exists. It is not one transaction: if it stops
  part way, delete the families it restored and run it again.
- `npm run test:backup` checks the whole cycle against the real project: export,
  lose two families and one parent's account, restore, and compare every row
  (15 checks). It touches only the families it made, and deletes them afterwards.

**Weekly on this Mac:** `supabase/install_backup_schedule.sh` runs the export every
Sunday at 10:00 into `~/math-sheets-backups/`, keeping the newest 8, with a log in
`backup.log` there. A Mac that is asleep then runs it when it wakes; one that is
shut down skips that week. macOS does not let background jobs read `~/Documents`,
so the installer copies the scripts and the two keys the export needs (URL and
secret key, readable by you only) to `~/Library/Application Support/math-sheets/`.
Run it again after changing `backup.mjs` or the secret key. `--remove` stops it.
The backups hold children's work: never put them in the repository.

## Limits of the free plan

500 MB of data, 1 GB of photos, no backups, and the project pauses after a week
without use (checked December 2, 2026). So the records are exported on a
schedule, and the limits are checked again before launch.
