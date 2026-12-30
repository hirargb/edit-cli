<p align="center">
  <img alt="The logo of edit: a white letter e beside a blue cursor" src="docs/images/logo-v1.png" width="128">
</p>

<h1 align="center">edit</h1>

<p align="center">
  <b>A whole text editor in 3.5 MB.</b><br>
  Opens code, CSV and Markdown in a window or right in your terminal.<br>
  Written in <a href="https://blood-lang.org">Blood</a>. No Electron inside.
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-3b3f46"></a>
  <a href="#quickstart"><img alt="macOS and Linux" src="https://img.shields.io/badge/platform-macOS_%7C_Linux-3b3f46"></a>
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

On a Mac you need Apple silicon and macOS 15 or later. On Linux, x64 and arm64 both work, and the program is one file that needs nothing else.

**Homebrew**

```sh
brew tap hirargb/edit-cli https://github.com/hirargb/edit-cli
brew trust --formula hirargb/edit-cli/edit-cli
brew install edit-cli
```

Homebrew 7 wants the `trust` line for any formula outside its own collection.

**Mac, without Homebrew**

```sh
curl -fL https://github.com/hirargb/edit-cli/releases/download/v0.5.1/edit-0.5.1-macos-arm64.tar.gz | tar -xz
mkdir -p ~/.local/bin && cp edit-0.5.1-macos-arm64/edit* ~/.local/bin/
```

**Linux, without Homebrew**

```sh
curl -fL https://github.com/hirargb/edit-cli/releases/download/v0.5.1/edit-0.5.1-linux-x64.tar.gz | tar -xz
mkdir -p ~/.local/bin && cp edit-0.5.1-linux-x64/edit ~/.local/bin/
```

On an ARM machine, write `arm64` instead of `x64`.

If your shell can't find `edit` after that, add `export PATH="$HOME/.local/bin:$PATH"` to `~/.zshrc` or `~/.bashrc` and open a new terminal.

Open a file. On a Mac you get a window, and your terminal stays free:

```sh
edit notes.md
```

Working over SSH, or just prefer the terminal? Stay there:

```sh
edit -t notes.md
```

That's it. There's nothing to configure.

On Linux, `edit` always stays in the terminal, so you can leave out `-t`.

## What it's for

- **Quick edits.** Fix a config, a script or a commit message and get back to work.
- **Huge files.** Open a 200 MB log and search it right away.
- **CSV and TSV.** Edit cells in a real table. Click a column to sort it, or press Cmd U to filter the rows. The file keeps its own order.
- **Markdown.** Press Cmd T to flip between the text and a preview. You can select and copy in both.
- **JSON.** Press Cmd J to format it. If it's broken, `edit` takes you to the mistake.
- **Word documents.** Read the text of DOC, DOCX, RTF and ODT files. Your changes go to a new `.txt`, never into the document.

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

`edit -t` against the terminal editors that ship with macOS. Lower is better.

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

<sub>Medians on an Apple M1. vim ran with syntax colors on. On macOS, `nano` opens `pico`. mg and pico win on typing and scrolling, and they don't color code. <a href="docs/BENCHMARKS.md">Every number, and how to run them yourself</a>.</sub>

The window can sort a CSV file with 1,000,000 rows in 0.1 to 0.2 seconds.

## Commands

| Goal | Command |
| --- | --- |
| Open a file, or create it | `edit notes.md` |
| Open it at line 120 | `edit main.rs:120` |
| Start with an empty file | `edit` |
| Stay in the terminal | `edit -t notes.md` |
| Wait until the window closes | `edit -w notes.md` |
| Print the version | `edit -v` |

`edit --help` lists everything.

Want Git to open your commit messages in `edit`? One line:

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

It's early. Here's what's missing, and what may surprise you:

- **There are no tabs, split views or plugins.** Each file gets its own window.
- **The preview** doesn't load images or open links, and the terminal doesn't have one.
- **Linux** has no window, and reading DOCX, RTF or ODT there takes [pandoc](https://pandoc.org).
- **Intel Macs and Windows** aren't supported.
- **UTF-16 and binary files** won't open. `edit` reads and writes UTF-8.
- **CSV cells with line breaks** show up as two rows.
- **Lines over 20,000 bytes** lose their colors.
- **Finder tags and hard links** are lost when you save, because `edit` writes a new file and swaps it in.
- **There's no Apple signature.** macOS warns you if you download `edit` with a browser. The commands above don't trigger that.

Your work is safer than it sounds:

- If a file changed on disk while you had it open, `edit` asks before it saves over it.
- If your terminal closes or something ends `edit -t`, unsaved text lands in a file next to the original.
- A read-only file stays as it is. You save your changes under another name.

## Build from source

<details>
<summary>Three lines on a Mac, one more on Linux.</summary>

[Install Blood](https://github.com/anomalyco/blood#install) first. On a Mac you also need the Xcode Command Line Tools. On Ubuntu:

```sh
sudo apt-get install clang lld zsh musl-dev
```

Then:

```sh
blood toolchain install 0.0.25
git clone https://github.com/hirargb/edit-cli && cd edit-cli
blood pkg fetch && tools/build.sh
```

You'll find the result in `out/`. On a Mac that's two programs, `edit` and `edit-window`. Keep them in the same folder.

</details>

## Docs

[How it works](docs/ARCHITECTURE.md) · [Benchmarks](docs/BENCHMARKS.md) · [Contributing](CONTRIBUTING.md)

## License

[MIT](LICENSE). Use it, change it, ship it. The parts of Blood inside are MIT too.
