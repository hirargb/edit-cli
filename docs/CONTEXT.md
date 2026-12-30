# Project notes

Background for whoever works on `edit` next. [ARCHITECTURE.md](ARCHITECTURE.md) explains how it works and why. This page holds what was asked for, the rules, what we learned and what's still open.

## What was asked for

All of this is from 29 and 30 December 2026.

- A tiny editor in Blood that opens very fast and handles code, JSON, text, Markdown, CSV and documents. The command is `edit`, and it works in every new shell.
- A real window, opened from the command line. The terminal version stays as `-t`.
- Fast drawing and scrolling, checked over 1,000 cycles for memory and CPU.
- Clean code: small files with one job, tests next to the code, a lint where every finding counts.
- CSV tables and a Markdown preview, and benchmarks with 1,000,000 lines.
- Benchmarks only against editors of a similar size. Full editors would be an unfair comparison.
- A public repository at `hirargb/edit-cli` with CI, no force pushes to `main`, releases and a Homebrew package. The license is MIT.
- Linux builds for x64 and arm64.
- Documents in short, plain English that tell the reader what to do.
- More tests before 0.5.0 goes out, and ready Linux downloads so nobody has to build it.
- Selecting and copying in the Markdown preview too, and a release 0.5.1 with it and the logo.
- A logo. macOS showed its picture for a command, with "exec" on it, for our window.

## Rules

- Ask before you download a newer compiler or add any package.
- Tests pass before anything is called done. Changes reach `main` by pull request, once the checks pass.
- No emoji, no em or en dashes, and text contrast of at least 4.5:1.
- Notes about anyone's own computer don't belong in this repository.

## Decisions that aren't obvious from the code

- **Brackets and quotes close themselves only in code and JSON.** A single quote never does, because in Rust and in prose it often stands alone.
- **Replace changes everything at once** unless you pick one at a time. That round starts at the cursor, wraps around and visits each match once.
- **A selection in a sorted table stays in one row,** because neighbors on screen aren't neighbors in the file.
- **We wrote our own Markdown parser,** about 600 lines. Blood's `md` package has about 10,900 and pulls in two more.
- **The one lint exception** is `large_copy_struct` for `Ink`. It's 72 bytes, the limit is 64, and it's copied on purpose.
- **CI has one Mac job.** Macs on GitHub are scarce, and a job that gets none within 15 minutes is dropped. Start it again when that happens.
- **CI uses no cache and no machine of our own,** because the repository takes pull requests from anyone.
- **A comment key without a known sign does nothing.** A wrong sign breaks the file, and Blood's color library doesn't know every language, so `comment_of` goes by the file ending.
- **The signals are watched before the file is read.** On Linux a thread that already runs would still end the program and lose the text.
- **A read-only file is refused,** even though swapping in a new file would work.
- **The window draws its logo in code and hands it to the Dock,** because a program without a bundle has no icon. The name below it is still the file name, `edit-window`. Only a real app bundle could change that, and an install would then be a folder.
- **Homebrew reads the formula from this repository.** A separate tap would need a token that can write to it.
- **0.4.0 was built and published from a Mac by hand,** because GitHub had no free Mac. Its tag wasn't on `main` yet, so its release run is red. Later versions go through `tools/release.sh`.

## What we learned about Blood

**The language**

- `is` is a keyword, and `$$` writes a dollar sign in a string.
- Files of a package share their names, tests included.
- A `const` from another package can't be a `match` pattern.
- To keep a `str` parameter, take a `view str` and call `.to_owned()`. To return a slice, call `.clone()`.
- `assert` prints its values only in a `test` itself. In a helper, use `dbg(x)` with `--show-output`.

**The window library**

- Keys only reach the node with focus. Text arrives through the input method, so without `set_ime_cursor` you get no letters.
- A sheet has to be a later child of a stack with `overlay: true` and `blocks_input: false`. Otherwise it loses the first keys after it opens.
- The content starts under the title bar. We draw the 28 pt strip at the top ourselves.
- `tabbed: true` gives us Cmd W as a normal key. Without it the system menu takes it, out of order with other keys.
- Every message triggers a full draw, and so does every event. That's why pointer moves only count while a button is down.
- A frame of code costs about 0.3 ms, and the number of text pieces decides that. One piece per color change is the minimum.
- There's no italic face. Ask for `.AppleSystemUIFontItalic` by name. The font file itself gives you its thinnest weight.

**Building and measuring**

- The number of tests says little. `tests/faults.py` with seed 1 noticed 72% of the faults before 0.5.0 and 83% after. Some faults change nothing you can see, so 100% isn't the goal: read the list.
- Code that splits work over cores needs a test that picks the number of parts. A Mac with 8 cores never has an odd one.
- Two builds at once stop each other with "superseded by a newer owner". Run them one after the other.
- `blood bench` counts instructions, which stay the same from run to run. Wall time doesn't. It refuses functions that `need` a service.
- Compare programs in turns and by CPU time.
- Attach a sampler after the first frame. During the start it stops the program in the loader.
- macOS redraws a covered window about once a second, so test pictures come from the last frame we drew.
- The window library counts clicks by the time they reach the window, 400 ms at most. A test sends a triple click with `clicks`, all in one step, or a slow computer splits it.
- On a locked screen macOS stops the opening animation of a window at 98% of its size and scales every click with it. `tests/hands.m` turns the animation off.
- A window in a test takes the keyboard from whoever is typing. `tests/hands.m` keeps it in the background and gives it its own clipboard.

## Not tested

- The window in everyday use: trackpad, a real input method, VoiceOver
- The real clipboard. Tests use a separate one
- Logging out with unsaved text

## Open questions

1. Should `edit -w` become the default editor for Git and other tools?
2. Should the preview load images and open links?
3. Does Linux need a window? It would add `wgpu-native`, which isn't from Blood's repository.
