# edit

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/window-dark-v1.png">
    <img alt="The window of edit with a code file open. The bracket at the cursor and its partner are underlined." src="docs/images/window-light-v1.png" width="810">
  </picture>
</p>

<p align="center">
  <b>A text editor in one 2.4 MB file.</b><br>
  Type <code>edit notes.md</code> and a window opens. Add <code>-t</code> and it stays in the terminal.<br>
  Written in <a href="https://github.com/anomalyco/blood">Blood</a>, for Macs with Apple silicon.
</p>

<p align="center">
  <a href="https://github.com/hirargb/edit-cli/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/hirargb/edit-cli/actions/workflows/ci.yml/badge.svg?branch=main"></a>
</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#use-it">Use it</a> ·
  <a href="#what-it-does">What it does</a> ·
  <a href="#keys">Keys</a> ·
  <a href="#benchmarks">Benchmarks</a> ·
  <a href="#good-to-know">Good to know</a>
</p>

## Install

You need macOS 15 or later, Apple silicon, and the Xcode Command Line Tools (`xcode-select --install`).

1. [Install Blood](https://github.com/anomalyco/blood#install), then the version that this project is pinned to:

   ```sh
   blood toolchain install 0.0.25
   ```

2. Build `edit`. The second command downloads Blood's own packages and checks them against `package.lock`.

   ```sh
   git clone https://github.com/hirargb/edit-cli && cd edit-cli
   blood pkg fetch
   tools/build.sh
   ```

3. Put it on your `PATH`:

   ```sh
   mkdir -p ~/.local/bin && cp out/edit out/edit-window ~/.local/bin/
   ```

If your shell does not find `edit`, add `export PATH="$HOME/.local/bin:$PATH"` to your `~/.zshrc`.

## Use it

| Command | What happens |
| --- | --- |
| `edit notes.md` | opens a file, or starts a new one with that name |
| `edit main.rs:120` | opens it at line 120, as does `edit +120 main.rs` |
| `edit` | starts an empty text |
| `edit -t notes.md` | stays in the terminal, for example over ssh |
| `edit -w notes.md` | gives the prompt back only when the window closes |

Git needs that last one:

```sh
git config --global core.editor "edit -w"
```

## What it does

- **Code.** Colours for the usual languages. The partner of a bracket is underlined, and Cmd B goes there. Brackets and quotes close themselves.
- **JSON.** Cmd J lays it out and tells you where a mistake is.
- **CSV and TSV.** Shown as a table with cells you can edit. Tab goes to the next cell, and Cmd T shows the plain text.
- **Markdown and text.** Long lines wrap at words.
- **DOC, DOCX, RTF and ODT.** You get the words. A save makes a new `.txt` file and leaves the document alone.
- **Replace.** All matches at once, or one at a time with a question at each.
- **Your work.** If the file changed on the disk after you opened it, a save asks first. If the terminal closes, unsaved text goes into a file beside the original.

## Keys

F1 shows all of them. In the terminal, use Ctrl in the place of Cmd.

| Key | Window |
| --- | --- |
| Cmd S, Cmd Shift S | save, save under another name |
| Cmd O, Cmd W | open another file, close the window |
| Cmd F, Cmd G | find, next match |
| Cmd R | replace |
| Cmd L | go to a line |
| Cmd B | go to the partner of a bracket |
| Cmd D, Cmd K | double the line, delete the line |
| Cmd / | comment the line, or take that away |
| Option up, Option down | move the line |
| Cmd E | wrap long lines, or let them run on |
| Cmd +, Cmd -, Cmd 0 | larger, smaller and usual letters |

A few keys differ in the terminal: Ctrl Q leaves, Ctrl O saves under another name, Ctrl N finds the next match and Ctrl G goes to a line.

## Benchmarks

The terminal version against the small editors that come with macOS. Lower is better.

| | edit -t | vim, colours on | nano (pico) | mg |
| --- | ---: | ---: | ---: | ---: |
| Colours code | yes | yes | no | no |
| Start with a code file | 12.8 ms | 43.1 ms | 11.0 ms | **8.9 ms** |
| 200 MB log, first text | **127 ms** | 421 ms | 7,190 ms | 4,276 ms |
| Key to letter | 0.15 ms | 0.30 ms | **0.12 ms** | 0.15 ms |
| Processor time to scroll a line | 0.08 ms | 0.34 ms | 0.05 ms | **0.04 ms** |
| Memory, code file | 8 MB | 9 MB | 4 MB | **2 MB** |

<sub>Middle values on an M1 that had other work to do, so read them as a comparison and not as records. `mg` and `pico` are smaller programs that show no colours, and they win where little has to happen. On macOS, `nano` starts `pico`. <a href="docs/BENCHMARKS.md">Every number, how it was measured, and how to run it yourself</a>.</sub>

The window is there in about 0.2 s, for a small file and for the 200 MB log alike, and a key is on the screen one frame later.

## Good to know

It is young. These things are not there, or not as you may expect:

- **Only Macs with Apple silicon.**
- **One file for each window.** There are no tabs, no split view, no plugins and no settings file.
- **It saves UTF-8.** It refuses UTF-16 and files that are not text.
- **A save puts a new file in the place of the old one.** Rights and links stay. Finder tags and hard links do not.
- **Very long lines are plain.** Over 20,000 bytes a line has no colours, and over 100,000 bytes it does not wrap.
- **CSV cells with a line break in them** show as two rows.

## Work on it

[CONTRIBUTING.md](CONTRIBUTING.md) has the layout of the code, the tests and the rules. [docs/CONTEXT.md](docs/CONTEXT.md) has the decisions and their reasons.
