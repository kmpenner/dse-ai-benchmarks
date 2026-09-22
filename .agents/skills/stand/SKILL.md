---
name: stand
description: Automation to run when you stand up and finish working on the project.
---

> **Drive is a plain file mirror, not a git remote** (decided 2026-09-22). Do not add a git remote
> pointing into `gdrive:Research/SSHRC/IDG` or `~/Cloud/gdrive/Research/SSHRC/IDG`. rclone excludes
> `.git/**`, so a repo living in the Drive folder has its files overwritten on every sync while its
> `.git` falls behind, leaving hundreds of phantom "staged" changes (what happened before this date).

When the user types `/stand`, you should perform the following actions:
1. **Before pushing anything**, check whether Google Drive has changes that aren't reflected locally — a collaborator (e.g. Demarquis) may have edited or added files directly on Drive since the last sync. `rclone sync` only pushes local → Drive, so skipping this check risks silently overwriting/losing their work.
   ```
   rclone check /home/kmpenner/projects/Research/SSHRC/IDG gdrive:Research/SSHRC/IDG --exclude ".claude/**" --exclude "/.claude/**" --exclude ".venv/**" --exclude "/.venv/**" --exclude "**/.venv/**" --exclude ".git/**" --exclude "/.git/**" --exclude "**/.git/**" --exclude "__pycache__/**" --exclude "**/__pycache__/**" --exclude ".pytest_cache/**" --exclude "**/.pytest_cache/**" --exclude "*.egg-info/**" --exclude "**/*.egg-info/**" --combined - 2>&1 | grep -v "^= "
   ```
   Read the output:
   - `-` prefix = file exists on Drive but not locally (missing locally — likely something added directly on Drive).
   - `*` prefix = file exists on both sides but differs (content changed on one or both sides).
   - `+` prefix = file exists locally but not on Drive (fine — new local work not yet pushed, not a conflict).

   For every `-` or `*` file, compare timestamps to see which side is newer:
   ```
   rclone lsl gdrive:Research/SSHRC/IDG/<path>
   stat --format="%y  %s bytes  %n" /home/kmpenner/projects/Research/SSHRC/IDG/<path>
   ```
   Present a short table (file, local time/size, Drive time/size) to the user. **Do not auto-resolve** — ask the user how to proceed (e.g. pull the Drive version down first, view a diff, or proceed with the push anyway) before continuing to step 3. If there's nothing beyond `+` (local-only additions), it's safe to proceed straight to step 3 without asking.
2. **Sanity-check what's about to go to Drive**, borrowed from the RELS project's pre-commit check — scan for things that shouldn't be pushed: oversized files, 0-byte files (often a broken download/export rather than real content), and filenames that look like secrets/credentials.
   ```
   find /home/kmpenner/projects/Research/SSHRC/IDG \( -path "*/.claude/*" -o -path "*/.venv/*" -o -path "*/__pycache__/*" -o -path "*/.pytest_cache/*" -o -path "*.egg-info*" \) -prune -o -type f \( -size +50M -o -empty \) -print | while read -r f; do
     printf '%s\t%s bytes\n' "$f" "$(stat -c%s "$f")"
   done
   find /home/kmpenner/projects/Research/SSHRC/IDG \( -path "*/.claude/*" -o -path "*/.venv/*" \) -prune -o -type f -iregex '.*\(\.env\|credentials\|secret\|token\|apikey\|api_key\|id_rsa\|\.pem\)[^/]*$' -print
   ```
   Also list files that git **tracks even though `.gitignore` excludes them** — a pattern that silently
   fails to match (e.g. a filename with a non-breaking space U+00A0) lets copyrighted scans or secrets
   into history this way; that is how the Chaparro Gómez PDF got committed in `fc9fbf3`:
   ```
   git -C /home/kmpenner/projects/Research/SSHRC/IDG ls-files -ci --exclude-standard
   ```
   Expected output is empty. For each hit, ask the user whether to untrack it (`git rm --cached`) or fix the pattern.
   If anything turns up, tell the user what and why before proceeding — don't silently push or silently exclude. A large file might be intentional (a manuscript scan, a dataset); a 0-byte file or a credentials-shaped filename almost never is.
3. Explain to the user that you are synchronizing the local project changes to Google Drive.
4. Run the `rclone sync` command to push changes from the local workspace to Google Drive:
   `rclone sync /home/kmpenner/projects/Research/SSHRC/IDG gdrive:Research/SSHRC/IDG --exclude ".claude/**" --exclude "/.claude/**" --exclude ".venv/**" --exclude "/.venv/**" --exclude "**/.venv/**" --exclude ".git/**" --exclude "/.git/**" --exclude "**/.git/**" --exclude "__pycache__/**" --exclude "**/__pycache__/**" --exclude ".pytest_cache/**" --exclude "**/.pytest_cache/**" --exclude "*.egg-info/**" --exclude "**/*.egg-info/**" --progress`

   `.claude/` is excluded deliberately: it's a per-machine symlink to `.agents/skills`
   (the actual cross-machine-synced skills folder), so it should never be pushed as its
   own copy on the Drive side.

   `.venv/`, `__pycache__/`, `.pytest_cache/`, `*.egg-info/` are excluded because they're
   disposable Python build/dependency artifacts, fully reproducible from each project's
   `requirements.txt` (e.g. `editio-bench/.venv` alone is ~70MB, most of the repo's
   size) — never worth syncing, and large enough to trip Drive API rate limits.
5. Check the exit status of the command and report back to the user if the synchronization was successful or if there were errors.
6. Check that `.claude/skills` is a symlink pointing at `../.agents/skills` (this is what makes
   skills installed via `npx skills` visible cross-machine). If it's missing, or exists as a real
   directory/copy instead of a symlink, fix it:
   ```
   if [ ! -L /home/kmpenner/projects/Research/SSHRC/IDG/.claude/skills ]; then
     mkdir -p /home/kmpenner/projects/Research/SSHRC/IDG/.claude
     rm -rf /home/kmpenner/projects/Research/SSHRC/IDG/.claude/skills
     ln -s ../.agents/skills /home/kmpenner/projects/Research/SSHRC/IDG/.claude/skills
   fi
   ```
   Report to the user if the symlink was missing and had to be (re)created.
