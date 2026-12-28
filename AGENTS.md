This is a Blood package (`package.blood` + `.blood` files).
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
Run `blood check` and `blood test` after edits (both auto-sync disk).

## This project

- `edit` opens a text in a window of its own (the user, 29 Dec 2026: "it should be an UI not cli based but UI opens using cli"); `-t` stays in the terminal. `README.md` has the parts, the tests and the limits.
- The compiler is pinned to 0.0.25 in `package.blood`. Libraries come only from Blood's own repo: `terminal`, `syntax`, `ui`, `ui.app` and `ui.tokens`.
- `app.blood` stays free of disk and terminal, so each key can be tested. Add a test with each new key.
- Before a new program goes to `~/.local/bin/edit`: `blood test`, then `tests/window.py` and `tests/real.py` on the built program.
- Never open a live window in a test without `tests/hands.m`: it would take the keyboard from the user.

