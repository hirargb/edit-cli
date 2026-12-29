This is a Blood workspace of two packages: `edit` (this folder) and `edit.window` (`window/`), each with its `package.blood`.
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
Run `blood check` and `blood test` after edits (both auto-sync disk).

## This project

- Read `docs/CONTEXT.md` first: what was asked for, the rules, the lessons on Blood and the open questions. Write each new direction there the same day, in plain English. `docs/ARCHITECTURE.md` says how the program works.
- Write documents in short, plain English with contractions. Tell the reader what to do.
- `edit` opens a text in a window of its own (the user, 29 Dec 2026: "it should be an UI not cli based but UI opens using cli"); `-t` stays in the terminal. `README.md` is for people who use it, `CONTRIBUTING.md` has the tests and the release, `docs/BENCHMARKS.md` the comparison with other editors.
- The compiler is pinned to 0.0.25 in `workspace.blood`. Libraries come only from Blood's own repo: `terminal`, `syntax`, `ui`, `ui.app` and `ui.tokens`.
- `edit` must never name `ui` as a dependency: it would load the window parts of macOS at each start in the terminal. Code of the window names things of the editor with their package: `edit.App`.
- `editor/` stays free of disk, terminal and window, so each key can be tested. Add a test with each new key, and see it fail once.
- `tools/check.sh` must say "good" before a commit: no lint finding, no line over 120 characters, no file over 300 lines, tests pass.
- One file has one job. A key table only names what happens; the steps stand in a function with a name.
- Catch a failure by its name, never all alike with `_`. An exception to the lint goes into `blood-lint.json` with its reason in `docs/CONTEXT.md`.
- A test that fails at times is a fault to mend, not to run again. Wait for a result, never for a fixed time.
- What a draw needs is found before it, once (`App.know`, `Colours.at`). The draw of the window changes nothing.
- Before a new program goes to `~/.local/bin/edit`: `tools/build.sh`, then `tools/test.sh`.
- `reference/blood` is Blood's own source at v0.0.25, to read only. It is not in git; `git clone --depth 1 --branch v0.0.25 https://github.com/anomalyco/blood reference/blood` brings it back.
- Never open a live window in a test without `tests/hands.m`: it would take the keyboard from the user.

