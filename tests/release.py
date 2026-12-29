#!/usr/bin/env python3
"""Tests tools/release.sh against a repository in a temporary folder and a stand-in for `gh`, so nothing
reaches GitHub:   python3 -I tests/release.py"""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = tempfile.mkdtemp(prefix="edit-release-"); bad = 0
os.mkdir(D + "/bin")
with open(D + "/bin/gh", "w") as f: f.write(f'#!/bin/sh\necho "$@" >> {D}/asked\ncase "$1" in run) cat {D}/state;; esac\n')
os.chmod(D + "/bin/gh", 0o755)
ENV = {**os.environ, "PATH": D + "/bin:" + os.environ["PATH"], "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
       **{f"GIT_{who}_{what}": "test@example.invalid" for who in ("AUTHOR", "COMMITTER") for what in ("NAME", "EMAIL")}}

def git(*a, cwd=D + "/work"): return subprocess.run(["git", *a], cwd=cwd, env=ENV, check=True, capture_output=True, text=True).stdout.strip()

def main(a="1.2.3", b="1.2.3", c="1.2.3"):
    """Puts these versions on main: of the package, of the window and of the program."""
    for name, text in (("package.blood", f'    version: "{a}"\n'), ("window/package.blood", f'    version: "{b}"\n'),
                       ("shell/main.blood", f'const VERSION: str = "edit {c}\\n"\n')):
        os.makedirs(os.path.dirname(f"{D}/work/{name}") or ".", exist_ok=True); open(f"{D}/work/{name}", "w").write(text)
    git("add", "-A"); git("commit", "--quiet", "--allow-empty", "-m", "a change"); git("push", "--quiet", "origin", "main")

def release(typed="", state="success", *words):
    open(D + "/state", "w").write(state + "\n"); open(D + "/asked", "w").close()
    r = subprocess.run(["zsh", D + "/work/tools/release.sh", *words], env=ENV, input=typed + "\n", capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr

def ok(name, good, more=""):
    global bad
    bad += not good; print("ok   " if good else "FAIL ", name, "" if good else more)

tags = lambda: git("tag", cwd=D + "/remote").split()
git("init", "--quiet", "--bare", "-b", "main", D + "/remote", cwd=D); git("clone", "--quiet", D + "/remote", D + "/work", cwd=D)
git("checkout", "-q", "-b", "main"); os.mkdir(D + "/work/tools"); shutil.copy(HERE + "/tools/release.sh", D + "/work/tools/")

main("1.2.3", "1.2.2"); r = release("1.2.3"); ok("refuses another version of the window", r[0] == 1 and "window/package.blood" in r[1] and not tags(), r)
main("1.2.3", "1.2.3", "1.2.2"); r = release("1.2.3"); ok("refuses another version of the program", r[0] == 1 and "--version" in r[1] and not tags(), r)
main()
for state in ("failure", "", "cancelled"):
    r = release("1.2.3", state); ok(f"refuses when the checks say {state or 'nothing'}", r[0] == 1 and "not passed" in r[1] and not tags(), r)
for typed in ("", "yes", "1.2"):
    r = release(typed); ok(f"publishes nothing after {typed!r}", r[0] == 1 and "nothing was published" in r[1] and not tags(), r)
r = release("", "success", "--rehearse"); ok("a rehearsal sets no tag", r[0] == 0 and not tags() and "workflow run release.yml --ref main" in open(D + "/asked").read(), r)
r = release("1.2.3", "success", "--other"); ok("refuses words that it does not know", r[0] == 1 and not tags(), r)
# Work that is not on main at GitHub has no part in a release.
top = git("rev-parse", "HEAD"); git("commit", "--quiet", "--allow-empty", "-m", "only here")
r = release("1.2.3"); ok("sets the tag on main as GitHub has it", r[0] == 0 and tags() == ["v1.2.3"] and git("rev-parse", "v1.2.3^{commit}", cwd=D + "/remote") == top, r)
ok("asks for the checks of that same commit", f"--commit {top}" in open(D + "/asked").read())
r = release("1.2.3"); ok("refuses a version that is out already", r[0] == 1 and "exists already" in r[1], r)
shutil.rmtree(D)
print("release:", "good" if not bad else f"{bad} failed"); sys.exit(bad > 0)
