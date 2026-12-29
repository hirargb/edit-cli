<h1 align="center">edit</h1>

<p align="center">
  <b>A whole text editor in 3.5 MB.</b><br>
  Code, CSV tables and Markdown, in a window or in your terminal. Written in <a href="https://blood-lang.org">Blood</a>.
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-3b3f46"></a>
  <a href="#quickstart"><img alt="macOS on Apple silicon" src="https://img.shields.io/badge/platform-macOS_(Apple_silicon)-3b3f46"></a>
  <a href="https://blood-lang.org"><img alt="Written in Blood" src="https://img.shields.io/badge/written_in-Blood-b3202c"></a>
  <a href="https://github.com/hirargb/edit-cli/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/hirargb/edit-cli/actions/workflows/ci.yml/badge.svg?branch=main"></a>
</p>

<p align="center">
  <a href="#quickstart">Quickstart</a> ·
  <a href="#what-its-for">What it's for</a> ·
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#commands">Commands</a> ·
  <a href="#keys">Keys</a> ·
  <a href="#docs">Docs</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/window-dark-v1.png">
    <img alt="The edit window with a code file open and a matching pair of brackets underlined" src="docs/images/window-light-v1.png" width="810">
  </picture>
</p>

## Quickstart

You need a Mac with Apple silicon and macOS 15 or later.

**Homebrew**

```sh
brew tap hirargb/edit-cli https://github.com/hirargb/edit-cli
brew trust --formula hirargb/edit-cli/edit-cli
brew install edit-cli
```

Homebrew 7 asks for the second line, because the formula is not in its own collection.

**Without Homebrew**

```sh
curl -fL https://github.com/hirargb/edit-cli/releases/download/v0.4.0/edit-0.4.0-macos-arm64.tar.gz | tar -xz
mkdir -p ~/.local/bin && cp edit-0.4.0-macos-arm64/edit* ~/.local/bin/
```

If your shell can't find `edit` after that, add `export PATH="$HOME/.local/bin:$PATH"` to `~/.zshrc` and open a new terminal.

Open a file in a window:

```sh
edit notes.md
```

Or stay in the terminal:

```sh
edit -t notes.md
```

## What it's for

- **Quick edits.** Change a config, a script or a commit message, then get back to work.
- **Big files.** Open a 200 MB log and search it right away.
- **CSV and TSV.** Edit cells in a table. Click a column to sort it, or press Cmd U to filter the rows.
- **Markdown.** Press Cmd T to switch between the text and a preview.
- **JSON.** Press Cmd J to format it. If the JSON is broken, `edit` shows you where.
- **Word documents.** Read the text of DOC, DOCX, RTF and ODT files. Saving creates a `.txt` file and leaves the original alone.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/table-dark-v1.png">
    <img alt="A CSV file of chemical elements shown as a table, sorted by atomic mass" src="docs/images/table-light-v1.png" width="810">
  </picture>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/preview-dark-v1.png">
    <img alt="A Markdown file in the preview, with a code block, a task list and a table" src="docs/images/preview-light-v1.png" width="810">
  </picture>
</p>

## Benchmarks

`edit -t` against the terminal editors that come with macOS. Lower is better.

| | edit -t | vim | nano (pico) | mg |
| --- | ---: | ---: | ---: | ---: |
| Open a code file | **6.6 ms** | 51.7 ms | 16.1 ms | 9.6 ms |
| Open a 200 MB log | **88 ms** | 810 ms | 10,605 ms | 5,844 ms |
| Open 1,000,000 lines | **31 ms** | 225 ms | 3,617 ms | 2,019 ms |
| Find a word in line 900,000 | **67 ms** | 380 ms | 260 ms | 283 ms |
| Show a typed letter | 0.28 ms | 0.67 ms | 0.16 ms | **0.13 ms** |
| CPU time to scroll one line | 0.23 ms | 0.57 ms | **0.05 ms** | **0.05 ms** |
| Memory with a code file open | 3 MB | 9 MB | 4 MB | **2 MB** |
| Syntax colors | yes | yes | no | no |

<sub>Median times on an M1 Mac that was also doing other work, with syntax colors on in vim. On macOS, `nano` opens `pico`. mg and pico win on typing, scrolling and, for mg, memory. <a href="docs/BENCHMARKS.md">Every number, and how to run them yourself</a>.</sub>

In the window, sorting a CSV file with 1,000,000 rows takes 0.1 to 0.2 seconds.

## Commands

| Goal | Command |
| --- | --- |
| Open a file, or create it | `edit notes.md` |
| Open it at line 120 | `edit main.rs:120` |
| Start with an empty file | `edit` |
| Stay in the terminal | `edit -t notes.md` |
| Wait until the window closes | `edit -w notes.md` |
| Print the version | `edit -v` |
| See every option | `edit -h` |

To write Git commit messages in `edit`:

```sh
git config --global core.editor "edit -w"
```

## Keys

Press F1 to see them all.

| Key | Action |
| --- | --- |
| Cmd S | Save |
| Cmd F, then Cmd G | Find, then go to the next match |
| Cmd R | Replace |
| Cmd L | Go to a line |
| Cmd B | Jump to the matching bracket |
| Cmd / | Comment or uncomment a line |
| Cmd D | Duplicate a line |
| Option Up, Option Down | Move a line |
| Cmd T | Preview Markdown, or show a CSV file as text |
| Cmd I, Cmd U | Sort a table, filter its rows |
| Cmd E | Turn line wrapping on or off |

In the terminal, most of these use Ctrl instead of Cmd. Ctrl Q quits, Ctrl G goes to a line, Ctrl N finds the next match and Alt S sorts a table.

## Good to know

It's early. Not there yet:

- **An Apple signature.** macOS warns you if you download `edit` with a browser. The commands above don't cause that.
- **Other systems.** There is no build for Intel Macs, Linux or Windows.
- **Tabs, split views, plugins and settings.** Each file gets its own window.
- **Images and links in the Markdown preview.** You see an image's description instead, and links don't open. The terminal has no preview.
- **Line breaks inside CSV cells.** Those cells show up as two rows.
- **Text that isn't UTF-8.** `edit` won't open UTF-16 or binary files.
- **Colors on very long lines.** Lines over 20,000 bytes are plain.

If a file changed on disk while you had it open, `edit` asks before it saves over it. Saving replaces the file with a new one, so Finder tags and hard links are lost.

## Build from source

You need the Xcode Command Line Tools and [Blood](https://github.com/anomalyco/blood#install).

```sh
blood toolchain install 0.0.25
git clone https://github.com/hirargb/edit-cli && cd edit-cli
blood pkg fetch && tools/build.sh
```

The two programs are then in `out/`. Keep them in one folder.

## Docs

[Benchmarks](docs/BENCHMARKS.md) · [Contributing](CONTRIBUTING.md) · [Design decisions](docs/CONTEXT.md)

## License

[MIT](LICENSE). The parts of Blood inside `edit` are MIT as well.
