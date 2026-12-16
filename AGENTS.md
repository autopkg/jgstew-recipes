# AGENTS.md

Guidance for AI agents working in this repo.

This is an AutoPkg recipe repository (`autopkg/jgstew-recipes`): YAML recipes in
per-vendor folders, with custom processors in `SharedProcessors/`.

**Read [CONTRIBUTING.md](CONTRIBUTING.md) first.** It is the source of truth for
the repository layout, development setup, how changes are validated, and the
processor conventions. [README.md](README.md) covers using the recipes. Do not
duplicate that content here - this file only adds agent-specific notes.

## Agent-specific notes

- **Validate before finishing**: run `pre-commit run --all-files` and make sure it
  passes. Judge the result by the exit code or by lines ending in `Failed`: some
  hooks (`validate-bes`, `check-recipe-conventions`) are verbose and print
  `- hook id:` plus file names even when they pass.
- **Don't hand-fix processor/recipe boilerplate**: run `check-processor-conventions`
  / `check-recipe-conventions` instead; they auto-fix most issues.
- **Keep files ASCII** (`verify-files-are-ascii` hook): emit any non-ASCII as `\u`
  escapes, not literal characters. This is the most common way generated edits
  break CI here.
- **Test recipes against this checkout**, not a `repo-add` copy: see
  CONTRIBUTING.md for the `autopkg run --search-dir ...` command.
- **Don't run `.bigfix` recipes without asking.** If a besapi config exists
  (`~/.besapi.conf`, `~/besapi.conf`, `/etc/besapi.conf`, or `./besapi.conf`),
  `BESImport` imports the content into that real BigFix server and
  `BigFixActioner` creates an Offer action. To test only the generated `.bes`
  files, hide the config by pointing `HOME` at an empty folder while keeping the
  Python user packages (`PYTHONUSERBASE` must come first, so it is resolved
  before `HOME` changes):
  `PYTHONUSERBASE="$(/usr/local/autopkg/python -m site --user-base)" HOME=<empty dir> autopkg run ...`.
  Passing `besapi_conf_file` does not help: it adds a config path, it never
  replaces the defaults. CI already skips `*.bigfix.recipe.yaml`.
- **`%var%` substitution only works for strings**: putting a dict variable such
  as `download_info` inside a string argument raises a `TypeError`. Pass it by
  name instead, e.g. `DictionaryKeyRead` with `input_dictionary: download_info`.
  `download_info` from `URLDownloaderPython` (`COMPUTE_HASHES: True`) already has
  `file_sha1`, `file_sha256`, and `file_size`, and `BigFixPrefetchItem` uses it,
  so no `FileHasher` step is needed.
- **Don't set `download_version` on `URLDownloaderPython`** in download recipes
  unless its built-in change detection (comparing the `ETag`, `Last-Modified`, and
  `Content-Length` headers with the previous download) does not work for that
  server and causes re-downloads. When set, `download_version` replaces the header
  checks entirely.
- **Commits include what the user has staged**, even changes that look unrelated
  to the task; don't leave them out.
