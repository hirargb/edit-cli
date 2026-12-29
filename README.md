# edit

A small, fast text editor, written in Blood 0.0.25. The command opens a window.

    edit notes.md        open a file
    edit +120 main.rs    open it at line 120
    edit main.rs:120     the same
    edit                 start a new text
    edit -w notes.md     the command ends when the window closes, for git and others
    edit -t notes.md     stay in the terminal, for example over ssh

It opens code, JSON, text, Markdown, CSV and TSV. From DOC, DOCX, RTF and ODT it shows the words;
a save makes a new `.txt` file and the document stays as it is. F1 shows the keys.
Cmd W or Cmd Q closes the window, and Ctrl Q leaves the terminal version.

## Build and test

    tools/build.sh                               builds out/edit
    tools/test.sh                                all tests on out/edit: code, terminal, window
    tools/bench.sh                               the work in a key, a scroll, a search and a frame
    python3 -I tests/start_speed.py out/edit     a start with a 200 MB file, as `edit FILE` does it
    python3 -I tests/soak.py out/edit            1,000 cycles of scroll, redraw and typing: memory and processor time
    python3 -I tests/window_speed.py out/edit    the window: start, key to frame, memory
    python3 -I tests/speed.py 'out/edit -t'      the same for the terminal version
    cp out/edit ~/.local/bin/edit.new && mv ~/.local/bin/edit.new ~/.local/bin/edit    installs it

`docs/CONTEXT.md` says what was asked, what was decided and why, and what is open.

## Parts

| File | What it does |
|---|---|
| `doc.blood` | the text: chunks of lines, edits, undo, search |
| `layout.blood` | columns, tabs, wide characters, wrapping, tables |
| `colour.blood` | the kind of a file, colours, Markdown |
| `app.blood` | what each key and mouse action does; no disk and no terminal |
| `draw.blood` | the parts of a row, for both, and the screen of the terminal |
| `window.blood` | the window: its picture, pointer, scrolling, bars and sheets |
| `tests/hands.m` | plays true events into the window, behind all others and without taking the keyboard |
| `file.blood` | open, save, documents, clipboard |
| `main.blood` | arguments and the main loop |
| `bench.blood` | what `tools/bench.sh` measures |

## Limits

- A save puts a new file in the place of the old one. Rights and links stay; Finder tags and hard links do not.
- UTF-16 and files that are not text are refused.
- A quoted CSV cell with a line break in it shows as two rows.
- Lines over 20,000 bytes have no colours, and lines over 100,000 bytes do not wrap.
- Each window is a program of its own, with its own mark in the Dock.
- The system side of the window keeps 16 letters at most while the program is busy; more are lost.
