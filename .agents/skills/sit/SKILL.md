---
name: sit
description: Automation to run when you sit down to start working on the project.
---

> **Drive is a plain file mirror, not a git remote** (decided 2026-09-22). Do not add a git remote
> pointing into `gdrive:Research/SSHRC/IDG` or `~/Cloud/gdrive/Research/SSHRC/IDG`. rclone excludes
> `.git/**`, so a repo living in the Drive folder has its files overwritten on every sync while its
> `.git` falls behind, leaving hundreds of phantom "staged" changes (what happened before this date).

When the user types `/sit`, you should perform the following actions:
1. **Before pulling anything, check for native Google Docs/Sheets/Slides in the Drive folder.** Plain `rclone sync` has no size or hash for these (they're not real files, just references), so a sync pulls them down as broken 0-byte stubs instead of usable content — this is the exact bug that silently emptied 25 files in the RELS project before its `/sit` was rewritten to export them properly. IDG doesn't currently have any (verified 2026-08-07), but check every time in case one gets created directly in Drive instead of uploaded as a file:
   ```
   rclone lsjson gdrive:Research/SSHRC/IDG --recursive 2>/dev/null | python3 -c "
   import json, sys
   items = json.load(sys.stdin)
   docs = [i for i in items if i.get('MimeType','').startswith('application/vnd.google-apps') and i.get('MimeType') != 'application/vnd.google-apps.folder']
   for d in docs: print(d['Path'], d['MimeType'])
   print(f'{len(docs)} native Google items found')
   "
   ```
   If any are found, **do not let the plain sync in step 4 touch them** — export each one first (`rclone copyto` with `--drive-export-formats docx` for Docs, `xlsx` for Sheets, `pptx` for Slides, or `md` if a Markdown export is preferred) into the matching local path, then add that specific file to the exclude list of the sync command in step 4 (`--exclude "<path>"`) so the plain sync doesn't clobber the exported copy with a stub. Tell the user this happened and why.
2. **Before pulling anything else**, check for local-only or locally-changed files that this sync would destroy. `rclone sync gdrive:... → local` is destructive in this direction: any file that exists locally but not on Drive gets **deleted**, and any file that differs gets overwritten with the Drive version. Local work done since the last `/stand` (new files, edits) is exactly what's at risk.
   ```
   rclone check /home/kmpenner/projects/Research/SSHRC/IDG gdrive:Research/SSHRC/IDG --exclude ".claude/**" --exclude "/.claude/**" --exclude ".venv/**" --exclude "/.venv/**" --exclude "**/.venv/**" --exclude ".git/**" --exclude "/.git/**" --exclude "**/.git/**" --exclude "__pycache__/**" --exclude "**/__pycache__/**" --exclude ".pytest_cache/**" --exclude "**/.pytest_cache/**" --exclude "*.egg-info/**" --exclude "**/*.egg-info/**" --combined - 2>&1 | grep -v "^= "
   ```
   Read the output:
   - `+` prefix = file exists locally but not on Drive — **this /sit would delete it**. This is the one to take most seriously here.
   - `*` prefix = file exists on both sides but differs — **this /sit would overwrite the local version**.
   - `-` prefix = file exists on Drive but not locally (fine — new Drive content the sync will safely add, not a conflict).

   For every `+` or `*` file, compare timestamps to see what's actually at stake:
   ```
   rclone lsl gdrive:Research/SSHRC/IDG/<path>          # omit this line entirely for `+` files, they don't exist on Drive
   stat --format="%y  %s bytes  %n" /home/kmpenner/projects/Research/SSHRC/IDG/<path>
   ```
   Present a short table (file, local time/size, Drive time/size where applicable) to the user. **Do not auto-resolve** — ask the user how to proceed (e.g. push local changes up first via `/stand`, view a diff, or proceed with the pull anyway and accept the loss) before continuing to step 3. If there's nothing beyond `-` (Drive-only additions), it's safe to proceed straight to step 3 without asking.
3. Explain to the user that you are synchronizing the project from Google Drive to the local workspace.
4. Run the `rclone sync` command to pull changes from Google Drive to the local workspace:
   `rclone sync gdrive:Research/SSHRC/IDG /home/kmpenner/projects/Research/SSHRC/IDG --exclude ".claude/**" --exclude "/.claude/**" --exclude ".venv/**" --exclude "/.venv/**" --exclude "**/.venv/**" --exclude ".git/**" --exclude "/.git/**" --exclude "**/.git/**" --exclude "__pycache__/**" --exclude "**/__pycache__/**" --exclude ".pytest_cache/**" --exclude "**/.pytest_cache/**" --exclude "*.egg-info/**" --exclude "**/*.egg-info/**" --progress`

   `.claude/` is excluded deliberately: it's a per-machine symlink to `.agents/skills`
   (the actual cross-machine-synced skills folder). Since `.claude/` never exists on the
   Drive side, a non-excluded sync would delete it locally every time this runs.

   `.venv/`, `__pycache__/`, `.pytest_cache/`, `*.egg-info/` are excluded because they're
   disposable Python build/dependency artifacts, fully reproducible from each project's
   `requirements.txt` — never on Drive to begin with, so without this exclusion a literal
   sync would delete the local `.venv` every time `/sit` runs.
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
   Report to the user if the symlink was missing and had to be (re)created -- that means this is
   a new machine, or `.claude/` was reset, since last `/sit` here.
