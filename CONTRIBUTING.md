# Contributing

Thanks for wanting to help. Bug reports and pull requests are both welcome.

## Reporting a bug

Open an issue with your version (`edit --version`), your system, whether you were in the window or the terminal, and what happened. A small file that shows the problem is the most useful thing you can send. Take anything private out of it first.

## Building and testing

Build it as in the [README](README.md#build-from-source). Before you send a change, run:

```sh
tools/check.sh    # lint, line and file length, code tests. A few seconds
tools/test.sh     # the same, plus the terminal and window tests. Mac only
```

On Linux, run the code tests with `blood test ./text ./editor ./shell` and the terminal tests with `python3 -I tests/real.py out/edit` and `python3 -I tests/hard.py out/edit`.

The window tests open real windows behind your other ones and use their own clipboard, so you can keep working.

| Where | What it covers |
| --- | --- |
| `*_tests.blood`, next to the code | Every key, the search bar, tables, Markdown, colors, undo |
| `tests/real.py` | The program in a terminal, the way you'd use it |
| `tests/hard.py` | Odd files, changes by other programs, signals, missing rights, text that tries to control the terminal |
| `tests/window.py` | The window, with real key and mouse events |
| `tests/faults.py` | The tests themselves |

`tests/faults.py` puts one small fault at a time into a copy of the code and checks that a test fails. It prints the faults nobody noticed, which tells you where a test is missing. `python3 -I tests/faults.py 30 7 editor/` tries 30 faults in `editor/`, picked by seed 7.

[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) explains how the code is laid out.

## Measuring

If your change is about speed or memory, say what you measured before and after.

| Script | What it measures |
| --- | --- |
| `tools/bench.sh` | Instructions for a keystroke, a scroll, a search and a frame |
| `tools/logo.sh` | The logo of the README, from the drawing in `window/icon.m` |
| `python3 -I tests/compare.py out/edit` | `edit -t` against other terminal editors, about 3 minutes |
| `python3 -I tests/compare.py out/edit --million` | The same with 1,000,000 lines, about 2 minutes |
| `python3 -I tests/table_speed.py out/edit` | Opening, sorting and filtering 1,000,000 CSV rows |
| `python3 -I tests/scroll_speed.py out/edit` | Scrolling code, a table and a long preview |
| `python3 -I tests/window_speed.py out/edit` | Window start, keystroke to frame, memory |
| `python3 -I tests/soak.py out/edit` | Memory and CPU over 1,000 cycles in live windows |

## Pull requests

- Keep a pull request to one change, with a test that fails without it.
- `tools/check.sh` has to say `check: good`.
- Don't add libraries from outside Blood's own repository.

By contributing you agree that your work is released under the [MIT license](LICENSE).

## Making a release

1. Set the version in `package.blood`, `window/package.blood` and `shell/main.blood`, and merge that.
2. Run `tools/release.sh --rehearse`. GitHub builds, tests and packs everything but publishes nothing.
3. Run `tools/release.sh`. It checks that `main` is ready, asks you to type the version and pushes the tag. GitHub does the rest.
4. Once the release is up, run `tools/brew.sh`. It updates the Homebrew formula. Change the version in the README's download commands for Mac and Linux, and merge it all.
