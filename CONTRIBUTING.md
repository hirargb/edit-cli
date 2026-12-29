# Contributing

Bug reports and pull requests are welcome.

## Report a bug

Open an issue with `edit --version`, your macOS version, whether it was the window or `-t`, what you did and what happened. A small file that shows the problem helps most. Take private text out of it first.

## Build and test

Build as in the [README](README.md#build-from-source). These need no other package:

```sh
tools/check.sh                               # compile, lint, line and file length, code tests
tools/test.sh                                # all of that, then the terminal and the window tests
python3 -I tests/release.py                  # the release command, with a stand-in for GitHub
tools/bench.sh                               # the work in a key, a scroll, a search and a frame
python3 -I tests/compare.py out/edit         # the table in docs/BENCHMARKS.md, about three minutes
python3 -I tests/soak.py out/edit            # 1,000 cycles in live windows: memory and processor time
python3 -I tests/compare.py out/edit --million   # a text of 1,000,000 lines, about two minutes
python3 -I tests/table_speed.py out/edit     # a CSV file of 1,000,000 rows: open, sort, filter
python3 -I tests/scroll_speed.py out/edit    # scroll of code, of that table and of a long preview
python3 -I tests/window_speed.py out/edit    # the window: start, key to frame, memory
python3 -I tests/speed.py 'out/edit -t'      # the terminal version: start, keys, large files
python3 -I tests/start_speed.py out/edit     # a start with a 200 MB file
```

The window tests open real windows behind all others and use a clipboard of their own. They do not take your keyboard.

## Where things are

| Folder | What is in it |
| --- | --- |
| `text/` | the text and what is known of it: lines and search, changes and undo, columns and wrapping, the order of rows, colours, the blocks and words of Markdown |
| `editor/` | what each key and mouse action does, without disk, terminal or window |
| `window/` | the second program: the window, its events, its picture, its table, its preview of Markdown, its bars and sheets |
| `shell/` | the program around it: arguments, disk, clipboard, the loop of the terminal, and the start of the window |
| `tests/` | drives the real program; `hands.m` plays true events into a window |
| `tools/` | build, check, test, bench, and the release: pack, tag, Homebrew |

A test file stands beside what it tests. `window/bench.blood` and `window/bench_page.blood` are what `tools/bench.sh` measures.

## Pull requests

- One change for each pull request, with a test that fails without it.
- `tools/check.sh` must say "good".
- If it is about speed or memory, say what you measured, before and after.
- Libraries come only from Blood's own repository.
- `main` takes no force push.

## Release

1. Set the version in `package.blood`, `window/package.blood` and `shell/main.blood`, and merge that.
2. Run `tools/release.sh --rehearse`. GitHub tests and packs `main`, and publishes nothing.
3. Run `tools/release.sh`. It looks whether `main` is ready, asks you to type the version, and pushes the tag.

GitHub then runs all tests again, and puts the programs that passed them into a release with their SHA-256. `tools/pack.sh` makes the same pack on your Mac.

4. When the release is there, run `tools/brew.sh`. It writes `Formula/edit-cli.rb` for the new version. Set the version in the download commands of the README too. Merge that, and Homebrew installs it.
