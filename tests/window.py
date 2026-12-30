#!/usr/bin/env python3
"""Drives the window of the real program: true key, mouse and scroll events of macOS, behind all
other windows, without taking the keyboard, and with a clipboard of its own.

    python3 -I tests/window.py <program> [folder for pictures]
"""
import json, os, shutil, subprocess, sys, tempfile, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
PROGRAM = os.path.abspath(sys.argv[1])
SHOTS = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else None
ROOT = tempfile.mkdtemp(prefix="edit-window-")
HANDS = os.path.join(ROOT, "hands.dylib")
subprocess.run(["clang", "-fobjc-arc", "-dynamiclib", "-framework", "AppKit", "-framework", "QuartzCore", "-framework", "Metal",
                os.path.join(HERE, "hands.m"), "-o", HANDS], check=True, stderr=subprocess.DEVNULL)

TESTS = []
def test(f): TESTS.append(f); return f

class Run:
    def __init__(self, name): self.dir = os.path.join(ROOT, name); os.mkdir(self.dir); self.name = name
    def file(self, name, text=None):
        p = os.path.join(self.dir, name)
        if text is not None: open(p, "w").write(text)
        return p
    def read(self, name): return open(os.path.join(self.dir, name)).read()
    def go(self, steps, *args, clip=None, inside=None, wait=True, home=None):
        """Plays the steps in a window and gives what it printed and how it ended."""
        s = self.file("steps", "wait 400\n" + steps.strip() + "\n")
        env = {**os.environ, "DYLD_INSERT_LIBRARIES": HANDS, "EDIT_HANDS": s}
        if clip is not None: env["EDIT_CLIP"] = clip
        if inside is not None: env["EDIT_HANDS_INSIDE"] = self.file("inside", "wait 400\n" + inside.strip() + "\n")
        r = subprocess.run([PROGRAM, *(["-w"] if wait else []), *args], env=env, cwd=self.dir, capture_output=True, text=True, timeout=14)
        return r
    def shot(self, name): return f"wait 120\nshot {SHOTS}/{self.name}-{name}.png" if SHOTS else "wait 1"

def colors(png):
    """How often each color stands in a picture."""
    bmp = png + ".bmp"
    subprocess.run(["sips", "-s", "format", "bmp", png, "--out", bmp], check=True, capture_output=True)
    b = open(bmp, "rb").read(); start = int.from_bytes(b[10:14], "little"); step = int.from_bytes(b[28:30], "little") // 8
    return Counter(zip(b[start + 2::step], b[start + 1::step], b[start::step]))

def has_keyword(png):
    """Whether a picture holds the violet that words of the language have, dark or light."""
    return any(red > green + 40 and blue > green + 60 for red, green, blue in colors(png))

def same(got, want):
    if got == want: return
    a, b = got.split("\n"), want.split("\n")
    if len(a) > 8:  # Of a long text, only the lines that differ.
        a = [(i, x) for i, x in enumerate(a) if i >= len(b) or x != b[i]]; b = [(i, b[i]) for i, _ in a if i < len(b)]
    raise AssertionError(f"got {a[:6]}, wanted {b[:6]}")
SAVE = "key 0 c s\nwait 80\n"
OUT = SAVE + "key 0 c w\nwait 300"

@test
def types_saves_and_closes(t):
    f = t.file("a.txt", "one\n")
    r = t.go("active\ntitle\ntype Hi, x\nwait 60\ntitle\n" + OUT, f)
    same(t.read("a.txt"), "Hi, xone\n"); same(str(r.returncode), "0")
    assert "active 0" in r.stdout, "it took the front"
    assert "title a.txt\n" in r.stdout and "title a.txt, not saved" in r.stdout, r.stdout

@test
def shows_its_logo_in_the_dock(t):
    logo = os.path.join(t.dir, "logo.png")
    t.go(f"logo {logo}\nkey 0 c w\nwait 300", t.file("a.txt", "one\n"))
    seen = colors(logo)
    blue = sum(n for (r, g, b), n in seen.items() if b > 230 and 90 < r < 160 and 150 < g < 200)
    white = sum(n for (r, g, b), n in seen.items() if min(r, g, b) > 225)
    assert 300 < blue < 900 and white > 900, f"{blue} blue and {white} white points"

@test
def close_asks_and_saves(t):
    f = t.file("a.txt", "one\n")
    t.go("type A\nkey 0 c w\n" + t.shot("question") + "\nkey 0 - esc\ntype B\nkey 0 c w\nwait 80\ntype s\nwait 300", f)
    same(t.read("a.txt"), "ABone\n")

@test
def keys_right_after_a_question_count(t):
    f = t.file("a.txt", "one\n")
    t.go("key 0 c l\nkey 0 - esc\ntype A\nkey 0 c w\nkey 0 - esc\ntype B\nkey 0 - f1\nkey 0 - esc\ntype C\nkey 0 c w\ntype s\nwait 300", f)
    same(t.read("a.txt"), "ABCone\n")

@test
def closes_at_once_when_all_is_taken_back(t):
    f = t.file("a.txt", "one\n")
    r = t.go("type AB\nkey 0 c z\nwait 60\ntitle\nkey 0 c w\nwait 300", f)
    same(t.read("a.txt"), "one\n"); same(str(r.returncode), "0"); assert "title a.txt\n" in r.stdout, r.stdout

@test
def a_read_only_file_goes_under_another_name(t):
    f = t.file("a.txt", "one\n"); os.chmod(f, 0o444); b = os.path.join(t.dir, "b.txt")
    t.go(f"type X\nkey 0 c s\n{t.shot('refused')}\nkey 0 cs s\nkey 0 c a\ntype {b}\nkey 0 - enter\nwait 100\nkey 0 c w\nwait 300", f)
    same(t.read("a.txt"), "one\n"); same(t.read("b.txt"), "Xone\n")

@test
def close_without_a_save(t):
    f = t.file("a.txt", "one\n")
    r = t.go("type A\nclose\nwait 80\ntype y\nwait 300", f)
    same(t.read("a.txt"), "one\n"); same(str(r.returncode), "0")

@test
def buttons_of_the_question(t):
    f = t.file("a.txt", "one\n")
    # The blue button stands at the right of the sheet in the middle of the window.
    t.go("type A\nkey 0 c w\nwait 150\n" + t.shot("before") + "\nmove 616 370\nwait 40\ndown 616 370\nup 616 370\nwait 300\nkey 0 - esc\nkey 0 c w\ntype y", f)
    same(t.read("a.txt"), "Aone\n")

@test
def mouse_places_picks_and_drags(t):
    f = t.file("a.txt", "alpha beta gamma\nsecond line here\nthird\n")
    # Letters are about 8 points wide after a margin of 4; rows are 20 points under a strip of 29.
    at = lambda col, row: (round(8.05 * (4 + col)), 29 + 20 * row + 10)
    x, y = at(8, 0); a = at(0, 1); b = at(6, 1); e = at(3, 2)
    t.go(f"down {x} {y}\nup {x} {y}\ndown {x} {y} 2\nup {x} {y}\ntype B\nwait 60\n"
         f"down {a[0]} {a[1]}\ndrag {b[0]} {b[1]}\nup {b[0]} {b[1]}\ntype 2nd\nwait 600\n"
         f"down {e[0]} {e[1]}\nup {e[0]} {e[1]}\ntype X\n" + OUT, f)
    same(t.read("a.txt"), "alpha B gamma\n2nd line here\nthiXrd\n")

@test
def shift_click_and_triple_click(t):
    f = t.file("a.txt", "alpha beta\nsecond\nthird\n")
    t.go("down 34 39\nup 34 39\ndown 74 39 1 s\nup 74 39\ntype X\nwait 700\nclicks 60 59 3\nkey 0 - back\n" + OUT, f)
    same(t.read("a.txt"), "X beta\nthird\n")

@test
def scrolls_and_clicks_what_is_seen(t):
    f = t.file("a.txt", "".join(f"line {i}\n" for i in range(1, 1001)))
    t.go("wheel 0 407\nwait 100\n" + t.shot("scrolled") + "\ndown 60 39\nup 60 39\nkey 0 c left\ntype X\n" + OUT, f)
    same(t.read("a.txt").split("\n")[20], "Xline 21")

@test
def rail_drags_to_the_end(t):
    f = t.file("a.txt", "".join(f"line {i}\n" for i in range(1, 1001)))
    t.go("down 915 40\ndrag 915 640\nup 915 640\nwait 80\n" + t.shot("end") + "\ndown 60 39\nup 60 39\nkey 0 c left\ntype X\n" + OUT, f)
    at = [i for i, l in enumerate(t.read("a.txt").split("\n")) if l.startswith("X")]
    assert at and at[0] > 900, at

@test
def copies_cuts_and_pastes(t):
    f = t.file("a.txt", "one\ntwo\n")
    t.go("key 0 c v\nkey 0 - enter\nkey 0 cs right\nkey 0 c x\nkey 0 c down\nkey 0 c v\nkey 0 c z\nkey 0 cs z\n" + OUT, f, clip="From\r\nelsewhere é")
    same(t.read("a.txt"), "From\nelsewhere é\n\ntwo\none")

@test
def finds_and_replaces(t):
    f = t.file("a.txt", "cat dog cat\ncat\n")
    t.go("key 0 c f\ntype cat\n" + t.shot("find") + "\nkey 0 - down\nkey 0 - esc\ntype X\nwait 40\n"
         "key 0 c r\nkey 0 c a\ntype cat\nkey 0 - enter\ntype cow\nkey 0 - left\ntype l\nkey 0 - back\n" + t.shot("replace") + "\nkey 0 - enter\n" + OUT, f)
    assert "cow" in t.read("a.txt") and "cat" not in t.read("a.txt"), t.read("a.txt")

@test
def goes_to_a_line(t):
    f = t.file("a.txt", "".join(f"line {i}\n" for i in range(1, 501)))
    t.go("key 0 c l\ntype 250\nkey 0 - enter\ntype X\n" + OUT, f)
    same(t.read("a.txt").split("\n")[249], "Xline 250")

@test
def opens_at_a_line(t):
    f = t.file("a.txt", "".join(f"line {i}\n" for i in range(1, 501)))
    t.go("type X\n" + OUT, f + ":120")
    same(t.read("a.txt").split("\n")[119], "Xline 120")

@test
def lays_out_json(t):
    f = t.file("a.json", '{"b":1,"a":[1,2]}')
    t.go("key 0 c j\n" + t.shot("json") + "\n" + OUT, f)
    same(json.dumps(json.loads(t.read("a.json"))), '{"b": 1, "a": [1, 2]}'); assert t.read("a.json").count("\n") > 4

@test
def shows_a_table_and_edits_a_cell(t):
    f = t.file("a.csv", "name,city,amount\nAda,London,12\nLin,Pune,7\n" + "".join(f"Person {i},Town {i},{i*37}\n" for i in range(3, 80)))
    t.go("key 0 - down\nkey 0 - tab\ntype X\n" + t.shot("table") + "\nkey 0 c t\n" + t.shot("text") + "\n" + OUT, f)
    same(t.read("a.csv").split("\n")[1], "Ada,X,12")

@test
def sorts_and_filters_a_table(t):
    rows = [f"Person {i},Town {i % 7},{i * 37 % 101}" for i in range(1, 90)]
    f = t.file("a.csv", "name,city,amount\n" + "\n".join(rows) + "\n")
    # A click on the name of the third column, twice: the largest amount is the first row.
    head = "down 225 39\nup 225 39\nwait 60\n"
    t.go(head + t.shot("up") + "\n" + head + t.shot("down") + "\ntype X\nkey 0 c u\ntype town 3\nwait 60\n" + t.shot("filter")
         + "\nkey 0 - enter\ntype Y\nkey 0 - esc\n" + OUT, f)
    got = t.read("a.csv").split("\n")
    by = sorted(range(89), key=lambda i: -int(rows[i].split(",")[2]))
    first = next(i for i in by if "Town 3" in rows[i])
    want = list(rows); want[by[0]] = "X" + want[by[0]]; want[first] = "Y" + want[first]
    same("\n".join(got), "\n".join(["name,city,amount", *want, ""]))

PAGE = """# A page to read

Some **strong** words, *slanted* ones, `code`, ~~gone~~ and a [link](https://a.b), which goes on so long that
the row has to end somewhere and the next one starts below it.

## Lists

- one
- two
  - inside
- [x] done
- [ ] open

3. three
4. four

> A quote that holds
> two lines.

```python
def f(x):
    return "text"  # note
```

| name | amount | side |
|------|-------:|:----:|
| a | 1 | b |
| longer name | 1,000 | c |

---

![A picture](x.png)

""" + "\n\n".join(f"Paragraph {i} of the page." for i in range(1, 60)) + "\n"

@test
def previews_markdown(t):
    f = t.file("a.md", PAGE)
    # Typing changes nothing in the preview. After a move to the end the text goes to the same place.
    t.go("key 0 c t\nwait 80\n" + t.shot("page") + "\ntype no\nwait 40\n" + t.shot("told") + "\nkey 0 c down\nwait 60\n" + t.shot("end")
         + "\nkey 0 c t\nwait 40\ntype X\n" + OUT, f)
    got = t.read("a.md"); at = got.index("X")
    same(got.replace("X", "", 1), PAGE)
    assert got[at + 1:].startswith("Paragraph ") and 30 < int(got[at + 11:].split()[0]) < 59, got[at:at + 40]

@test
def selects_and_copies_in_the_preview(t):
    f = t.file("a.md", "# Name\n\nSome **strong** words\n\n- one\n- two\n")
    # What the page gives is pasted over the text.
    t.go("key 0 c t\nwait 80\nkey 0 c a\nwait 40\n" + t.shot("all") + "\nkey 0 c c\nkey 0 c t\nkey 0 c a\nkey 0 c v\n" + OUT, f)
    same(t.read("a.md"), "Name\n\nSome strong words\n\n- one\n- two")
    # A drag from the left edge to far right of the first line.
    g = t.file("b.md", "First line here\n\nSecond\n")
    t.go("key 0 c t\nwait 80\ndown 60 66\ndrag 400 66\ndrag 800 66\nup 800 66\n" + t.shot("drag") + "\nkey 0 c c\nkey 0 c t\nkey 0 c a\nkey 0 c v\n" + OUT, g)
    same(t.read("b.md"), "First line here")

@test
def saves_under_a_name(t):
    t.go("type hello\nkey 0 c s\n" + t.shot("name") + "\nkey 0 c a\ntype " + os.path.join(t.dir, "new.txt") + "\nkey 0 - enter\nwait 100\ntitle\nkey 0 c w\nwait 300")
    same(t.read("new.txt"), "hello")

@test
def close_of_a_new_text_asks_for_a_name(t):
    r = t.go("type hello\nkey 0 c w\nwait 60\ntype s\nwait 60\ntype " + os.path.join(t.dir, "n.txt") + "\nkey 0 - enter\nwait 300")
    same(t.read("n.txt"), "hello"); same(str(r.returncode), "0")

@test
def keys_sheet_opens_and_closes(t):
    f = t.file("a.txt", "one\n")
    t.go("key 0 - f1\n" + t.shot("keys") + "\nkey 0 - esc\ntype X\n" + OUT, f)
    same(t.read("a.txt"), "Xone\n")

@test
def accents_and_other_scripts(t):
    f = t.file("a.txt", "नमस्ते 日本 👍 é\n")
    t.go("key 0 c right\ntype ñ日x\n" + t.shot("scripts") + "\nkey 0 - back\n" + OUT, f)
    same(t.read("a.txt"), "नमस्ते 日本 👍 éñ日\n")

@test
def small_window_and_size_of_letters(t):
    f = t.file("a.md", "# Title\n\n" + "A long line of plain words that must wrap in a small window. " * 4 + "\n")
    t.go("size 380 260\n" + t.shot("small") + "\nkey 0 c +\nkey 0 c +\nkey 0 c +\n" + t.shot("larger") + "\nkey 0 c 0\ntype X\n" + OUT, f)
    assert t.read("a.md").startswith("X# Title")

@test
def the_command_ends_and_the_window_stays(t):
    f = t.file("a.txt", "one\n")
    a = time.time(); t.go("", f, wait=False, inside="type X\n" + OUT); took = time.time() - a
    until = time.time() + 15
    while time.time() < until and t.read("a.txt") == "one\n": time.sleep(0.05)
    same(t.read("a.txt"), "Xone\n"); t.note = f"the command ended after {took*1000:.0f} ms"

@test
def opens_another_file_in_its_own_window(t):
    f = t.file("a.txt", "one\n"); b = t.file("b.txt", "two\n")
    t.go(f"key 0 c o\nkey 0 c a\ntype {b}\nkey 0 - enter\nwait 100\nkey 0 c w\nwait 300", f, inside="type X\n" + OUT)
    until = time.time() + 15
    while time.time() < until and t.read("b.txt") == "two\n": time.sleep(0.05)
    same(t.read("b.txt"), "Xtwo\n"); same(t.read("a.txt"), "one\n")

@test
def notices_a_change_on_the_disk(t):
    f = t.file("a.txt", "one\n")
    t.go(f"put {f} two\ntype X\nkey 0 c s\n" + t.shot("changed") + "\nkey 0 - esc\nkey 0 c w\nwait 60\ntype y\nwait 300", f)
    same(t.read("a.txt"), "two\n")

@test
def errors_stay_in_the_terminal(t):
    r = t.go("", t.dir)
    assert r.returncode != 0 and "edit:" in r.stderr and "window" not in r.stdout, (r.returncode, r.stderr)

@test
def the_command_refuses_before_a_window_opens(t):
    b = t.file("b.bin"); open(b, "wb").write(b"ab\0cd")
    for what, why in ((t.dir, "folder"), (b, "not a text file"), (os.path.join(t.dir, "no", "x.txt"), "no such folder")):
        r = t.go("", what, wait=False, inside="key 0 c w")
        assert r.returncode == 1 and why in r.stderr, (what, r.returncode, r.stderr)

@test
def a_fault_far_down_is_told_in_the_window(t):
    b = t.file("b.txt"); was = b"words\n" * 40000 + b"\0"; open(b, "wb").write(was); out = t.file("out.txt")
    # The window is there with an empty text of its own, and the file is not touched.
    t.go("", b, wait=False, inside=f"{t.shot('refused')}\ntype X\nkey 0 c s\nkey 0 c a\ntype {out}\nkey 0 - enter\nwait 300\nkey 0 c w")
    until = time.time() + 15
    while time.time() < until and not os.path.exists(out): time.sleep(0.05)
    time.sleep(0.1); same(t.read("out.txt"), "X"); assert open(b, "rb").read() == was

@test
def closes_brackets_and_goes_to_their_partner(t):
    f = t.file("a.rs", "")
    # Return opens a block; Cmd B goes from the end of the block to its start.
    t.go("type fn x() {\nkey 0 - enter\ntype say(\"hi\")\nkey 0 c down\n" + t.shot("pair") + "\nkey 0 c b\ntype /**/\n" + OUT, f)
    same(t.read("a.rs"), 'fn x() /**/{\n    say("hi")\n}')

@test
def replaces_one_at_a_time(t):
    f = t.file("a.txt", "cat 1\ncat 2\ncat 3\ncat 4\n")
    t.go("key 0 c r\ntype cat\nkey 0 - enter\ntype cow\n" + t.shot("with") + "\nkey 0 - tab\nwait 60\ntype y\n" + t.shot("each") + "\ntype n\ntype a\n" + t.shot("done") + "\n" + OUT, f)
    same(t.read("a.txt"), "cow 1\ncat 2\ncow 3\ncow 4\n")

@test
def shows_the_size_of_a_selection(t):
    f = t.file("a.txt", "one two\nthree\n")
    t.go("key 0 cs down\n" + t.shot("size") + "\nkey 0 c c\nkey 0 - right\nkey 0 c v\n" + OUT, f)
    same(t.read("a.txt"), "one two\nthree\n" * 2)

@test
def colours_far_down_are_put_right(t):
    f = t.file("a.rs", "/* open\n" + "let a = 1\n" * 60000)
    # All of it is a remark, but the first guess after the jump sees code. Its words have a colour of their own.
    p = t.file("right.png")
    t.go(f"key 0 c down\nwait 1500\nshot {p}\ntype X\n" + OUT, f)
    assert t.read("a.rs").endswith("let a = 1\nX")
    assert not has_keyword(p), "words of the language in a remark"

@test
def colours_the_words_of_the_language(t):
    f = t.file("a.rs", "let a = 1\n" * 30); p = t.file("code.png")
    t.go(f"wait 200\nshot {p}\nkey 0 c w\nwait 200", f)
    assert has_keyword(p), "no colour"

def one(f):
    t = Run(f.__name__); t.note = ""
    try: f(t); return (f.__name__, None, t.note)
    except Exception as e: return (f.__name__, f"{type(e).__name__}: {e}", "")

only = os.environ.get("ONLY")
todo = [f for f in TESTS if not only or only in f.__name__]
with ThreadPoolExecutor(3) as p: done = list(p.map(one, todo))
for n, bad, note in done: print("FAIL" if bad else "ok  ", n.replace("_", " "), "-", bad or note)
shutil.rmtree(ROOT)
bad = sum(1 for d in done if d[1]); print(f"{len(done) - bad} of {len(done)} pass"); sys.exit(bad > 0)
