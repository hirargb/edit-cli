# How it works

`edit` is a text editor in two small programs, both written in Blood. This page says what the parts are and why they're built this way.

## Ideas that shape everything

1. **Only touch what you see.** A frame reads and draws the visible lines, rows or blocks and nothing else. That's why a 200 MB log scrolls like a short note.
2. **Remember, don't recompute.** The start of every 16th line, the color state at the top of the view and the matches of a search are kept until the text changes.
3. **The editor knows no disk, no terminal and no window.** Everything in `editor/` takes a key and changes some state. So the tests can press every key without opening anything.
4. **Never risk the file.** A save writes a new file and swaps it in. A crash halfway leaves you the old text or the new one, never half of each.

## Two programs

```
edit notes.md                     edit -t notes.md
  edit                              edit
    checks the file                   runs the editor in your terminal
    starts edit-window and exits

  edit-window
    runs the editor in a window
```

The window library loads ten macOS frameworks, whether they're used or not. That cost every terminal start about 4 ms, so the window lives in its own program. `edit` looks for `edit-window` in its own folder, which is why the two have to stay together. With `-w`, `edit` turns into the window program, so whatever called it waits until the window closes.

## Where things are

| Folder | What's in it |
| --- | --- |
| `text/` | The text itself: lines, undo, search, wrapping, colors, sorting, and the Markdown parser |
| `editor/` | What each key and mouse action does |
| `shell/` | Arguments, files, the clipboard and the terminal |
| `window/` | The window: drawing, input, tables and the Markdown preview |
| `tests/` | Scripts that drive the real programs |
| `tools/` | Build, check, test, measure, release |

Code tests sit next to the code they test, in files ending in `_tests.blood`.

## Large files

Files over 1 MB are read and searched on all cores. Below that, starting the threads costs more than they save.

The command only reads the first 64 KB of a file before it starts the window, to catch folders, binary files and missing permissions while you're still looking at the terminal.

Colors depend on the lines above, for example when a comment runs over many lines. After a jump deep into a file, `edit` shows its best guess at once and corrects it when it has read the part above.

## Tables

Sorting and filtering never touch the file. They work on a list of row numbers, so a save keeps the original order.

A sort keeps the first 16 letters of each cell next to its row number and only goes back to the text when two cells start alike. That costs 48 bytes per row while it runs, and it's what brings 1,000,000 rows down to a fraction of a second.

Numbers sort before words, empty cells go last in both directions, and equal cells keep their order.

## Markdown preview

The preview lays out the blocks on screen and a few around them, and keeps them until the text or the width changes. Long code blocks and tables are split into parts of 60 lines, so one huge block can't hold up a frame.

A selection remembers a block, a piece of it and a letter, not a point on the screen. It stays right while you scroll, and another width clears it. A copy reads like the page: lists keep their signs, table cells get tabs between them, and code comes straight from the file.

It doesn't load images or open links. An image from the web would tell its owner that you opened the file.

Reference links show their text, HTML tags are dropped and footnotes stay as typed.

## Linux

Linux gets one static file built with musl, so it doesn't matter which distribution you use. It's compiled for generic processors and runs without AVX2.

There's no window. Blood's window library can open one on Linux, but it needs `wgpu-native`, Clang 19 and the development packages of seven more libraries.

Copying uses `wl-copy` or `xclip` when you're at a screen. Over SSH there's no clipboard to use, so `edit` hands the text to your terminal with an OSC 52 sequence, and it ends up on the computer you're sitting at. To paste from there, use your terminal's own paste key.

## Libraries

The only dependencies are packages from Blood's own repository: `terminal`, `syntax`, `ui`, `ui.app` and `ui.tokens`. The compiler is pinned to 0.0.25, because Blood is still pre-alpha and changes often. `package.lock` holds the hash of every package.

## Releases

A tag starts the release. GitHub checks that the tag is on `main` and matches the version in the code, runs every test, and publishes the exact files that passed. The job that's allowed to publish runs no code from this repository.

Every pull request also builds the packs and installs one with Homebrew, so packing problems show up long before a release.
