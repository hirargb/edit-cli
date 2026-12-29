#!/usr/bin/env python3
"""Drives the built program in a pseudo-terminal, as a person would.
Run: python3 -I tests/real.py <path of the edit program>
The clipboard tests use the separate `ruler` pasteboard of macOS, or a stand-in on Linux, so the real one
stays as it is."""
import os,sys,stat,shutil,subprocess,tempfile,time,signal,random,base64
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from term import Term
E=os.path.abspath(sys.argv[1]); D=tempfile.mkdtemp(prefix='edit-test-'); os.chdir(D)
D=os.getcwd()
good=bad=0; LINUX=sys.platform=='linux'
def ok(name,cond,more=''):
    """Counts a check. One that is given as a function may become true a little later, on a busy Mac."""
    global good,bad
    if callable(cond): cond=wait_for(cond)
    if callable(more): more=more()
    good+=bool(cond); bad+=not cond
    print(('pass  ' if cond else 'FAIL  ')+name+('' if cond else f'\n      {more}'))
def wait_for(cond,most=5):
    until=time.time()+most
    while time.time()<until:
        try:
            if cond(): return True
        except FileNotFoundError: pass  # not saved yet
        try: t.read(0.05)
        except OSError: time.sleep(0.05)  # the test has closed this terminal
    return False
def write(n,b): open(n,'wb').write(b if isinstance(b,bytes) else b.encode())
def read(n): return open(n,'rb').read()
def C(c): return bytes([ord(c.upper())-64])
UP,DOWN,RIGHT,LEFT=b'\x1b[A',b'\x1b[B',b'\x1b[C',b'\x1b[D'
def go(*a,cols=80,rows=24,env=None):
    t=Term([E,'-t',*a],cols,rows,env,D); t.read(0.25); return t

t=go('new.txt'); t.send('hello\rworld').send(C('s'),0.2)
ok('a new file is typed and saved',lambda: os.path.exists('new.txt') and read('new.txt')==b'hello\nworld',lambda: '\n'+t.show())
ok('a new file gets the usual rights',lambda: stat.S_IMODE(os.stat('new.txt').st_mode)==0o644,lambda: oct(os.stat('new.txt').st_mode))
t.send(C('q')); ok('it leaves with 0',t.end()==0)

# All with -t: a fault here then ends in this terminal and opens no window.
def told(*a): r=subprocess.run([E,'-t',*a],stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=10); return r.returncode,r.stdout,r.stderr
for a in ('-h','--help'): ok(f'{a} prints the help',told(a)[0]==0 and '\nUsage: edit' in told(a)[1],told(a))
for a in ('-v','--version'): ok(f'{a} prints the version',told(a)[0]==0 and told(a)[1].startswith('edit ') and told(a)[1].count('\n')==1,told(a))
ok('a wrong option is refused',told('--hlep')==(2,'','edit: there is no option --hlep. See `edit --help`.\n'),told('--hlep'))
ok('two files are refused',told('a','b')[0]==2,told('a','b'))
t=go('--','-x'); t.send('dash').send(C('s'),0.2).send(C('q')); t.end(); ok('after -- a name may start with a dash',lambda: read('-x')==b'dash'); os.path.exists('-x') and os.remove('-x')

write('run.sh','#!/bin/sh\r\necho 1\r\n'); os.chmod('run.sh',0o755); os.symlink('run.sh','link.sh')
t=go('link.sh'); t.send('x').send(C('s'),0.2).send(C('q')); t.end()
ok('a save keeps CRLF, rights and the link',lambda: read('run.sh')==b'x#!/bin/sh\r\necho 1\r\n' and stat.S_IMODE(os.stat('run.sh').st_mode)==0o755 and os.path.islink('link.sh'),lambda: read('run.sh'))
ok('no file is left beside it',lambda: sorted(os.listdir('.'))==['link.sh','new.txt','run.sh'],lambda: os.listdir('.'))

write('a.txt','one\n'); t=go('a.txt'); t.send('x'); time.sleep(0.02); write('a.txt','other text\n'); t.send(C('s'),0.2)
ok('it asks before it saves over a change of others',lambda: read('a.txt')==b'other text\n' and 'changed on the disk' in t.show(),lambda: t.show())
t.send('n').send(C('s'),0.2).send('y',0.2); ok('Y saves over it',lambda: read('a.txt')==b'xone\n',lambda: read('a.txt'))
write('a.txt','third\n'); t.send('\x1b[I',0.3); ok('an unchanged text is read again',lambda: ' 1  third' in t.show(),lambda: t.show())
t.send(C('q')); ok('and it leaves',t.end()==0)

t=go('a.txt'); t.send('zz').send(C('q')); ok('it asks before unsaved text is lost',lambda: 'Not saved' in t.show(),lambda: t.show())
t.send('s',0.2).send(C('q')); ok('S saves',t.end()==0 and read('a.txt')==b'zzthird\n',lambda: read('a.txt'))

t=go(); t.send('abc').send(C('s')).send('a.txt\r',0.2); ok('a new text asks before it takes the place of a file',lambda: 'exists already' in t.show() and read('a.txt')==b'zzthird\n',lambda: t.show())
t.send('n').send(C('s')).send('sub/no.txt\r',0.2); ok('a save that fails says so',lambda: 'Not saved: there is no such folder' in t.show(),lambda: t.show())
t.send(C('s')).send('b.py\r',0.2); ok('and then under a new name',lambda: os.path.exists('b.py') and read('b.py')==b'abc',lambda: t.show()); t.send(C('q')); t.end()

docs=('w.docx','w.doc')
write('w.html','<p>Letter from Jos\u00e9</p><p>Second line</p>'.encode('utf-16')); 
if LINUX:
    write('no.docx','x'); bare=os.path.join(D,'bare'); os.mkdir(bare)
    p=subprocess.run([E,'no.docx'],capture_output=True,text=True,env={'PATH':bare}); ok('a document without pandoc is refused with the reason',p.returncode==1 and 'it needs pandoc' in p.stderr,p.stderr)
    docs=('w.docx',) if shutil.which('pandoc') else (); print('note  pandoc is',shutil.which('pandoc') or 'not here, so no document is read')
    if docs: write('w.md','Letter from Jos\u00e9\n\nSecond line\n'); subprocess.run(['pandoc','w.md','-o','w.docx'],check=True)
else:
    for kind in ('docx','doc'): subprocess.run(['/usr/bin/textutil','-convert',kind,'w.html','-output','w.'+kind],check=True)
for f in docs:
    was=read(f); t=go(f)
    for _ in range(40):  # the converter of macOS is slow on a busy Mac
        if 'Second line' in t.show(): break
        t.read(0.25)
    s=t.show(); ok(f'{f} shows its words',lambda: 'Letter from José' in s and 'Second line' in s,s)
    t.send('!').send(C('s')).send(b'\r',0.3)
    if 'exists' in t.show(): t.send('y',0.3)
    ok(f'{f} stays, and the words go to w.txt',lambda: read(f)==was and read('w.txt').startswith('!Letter from José'.encode()),lambda: t.show()); t.send(C('q')); t.end(); 

write('old.txt','caf\u00e9\n'.encode('cp1252')); t=go('old.txt'); ok('an old encoding opens',lambda: "café" in t.show(),lambda: t.show()); t.send(C('q')); t.end()
for n,b,why in (('x.bin',b'ab\0cd','not a text file'),('u16.txt','hi'.encode('utf-16'),'UTF-16')):
    write(n,b); p=subprocess.run([E,'-t',n],capture_output=True,text=True); ok(f'{n} is refused with a reason',p.returncode==1 and why in p.stderr,p.stderr)
for n,why in (('.','it is a folder'),('no/x.txt','no such folder')):
    p=subprocess.run([E,'-t',n],capture_output=True,text=True); ok(f'{n} is refused',p.returncode==1 and why in p.stderr,p.stderr)

fake=os.path.join(D,'bin'); os.mkdir(fake)
# The stand-in for wl-copy leaves a process behind, as the real one does, and that must not hold up the editor.
tools={'wl-copy':f'cat > {D}/board; sleep 20 &','wl-paste':f'cat {D}/board'} if LINUX else {n:f'exec /usr/bin/{n} -pboard ruler' for n in ('pbcopy','pbpaste')}
for n,does in tools.items(): write(f'bin/{n}',f'#!/bin/sh\n{does}\n'); os.chmod(f'bin/{n}',0o755)
env={'PATH':fake+':'+os.environ['PATH'],'WAYLAND_DISPLAY':'test'}
write('c.txt','日本 "$HOME" `x` é\nnext\n'); t=go('c.txt',env=env); t.send(b'\x1b[1;2B').send(C('c'),0.3).send(b'\x1b[1;5F').send(C('v'),0.3).send(C('s'),0.2); t.send(C('q')); t.end()
ok('copy and paste keep every sign',lambda: read('c.txt').decode()=='日本 "$HOME" `x` é\nnext\n日本 "$HOME" `x` é\n',lambda: read('c.txt').decode())
if LINUX:
    ok('the copy reached the clipboard of the screen',lambda: read('board').decode()=='日本 "$HOME" `x` é\n')
    write('s.txt','over ssh é\n'); t=go('s.txt',env={'WAYLAND_DISPLAY':'','DISPLAY':''}); t.send(b'\x1b[1;2B').send(C('c'),0.3)
    ok('without a screen the terminal gets the copy',lambda: b'\x1b]52;c;'+base64.b64encode('over ssh é\n'.encode()) in t.raw,lambda: t.raw[-300:])
    t.send(b'\x1b[1;5F').send(C('v'),0.3).send(C('s'),0.2); ok('and the editor can paste it',lambda: read('s.txt').decode()=='over ssh é\nover ssh é\n',lambda: read('s.txt')); t.send(C('q')); t.end()
    t=Term([E,'s.txt'],80,24,None,D); t.read(0.25); ok('it opens in the terminal without -t',lambda: 'over ssh' in t.show(),lambda: t.show()); t.send(C('q')); t.end()
ok('the clipboard file is gone',lambda: not [f for f in os.listdir(os.environ.get('TMPDIR','/tmp')) if f.startswith('edit-clip-')])

big=('é日 line of a large paste\r'*200000).encode(); t=go('p.txt'); t0=time.time(); t.send(b'\x1b[200~'+big+b'\x1b[201~',0.4); el=time.time()-t0; t.send(C('s'),0.6).send(C('q')); t.end()
ok(f'a paste of {len(big)//1000000} MB comes in whole ({el:.1f} s)',lambda: read('p.txt')==big.replace(b'\r',b'\n'),lambda: len(read('p.txt')) if os.path.exists('p.txt') else 'none')

t=go('gone.txt'); t.send('not saved yet'); os.close(t.fd); time.sleep(0.5)
ok('text is kept when the terminal closes',lambda: os.path.exists('gone.txt.unsaved') and read('gone.txt.unsaved')==b'not saved yet',lambda: os.listdir('.'))
try: ok('and the program has ended',os.waitpid(t.pid,os.WNOHANG)[0]==t.pid)
except ChildProcessError: pass

t=go('gone.txt'); t.send('second'); os.close(t.fd); time.sleep(0.4)
ok('a second one does not take its place',lambda: read('gone.txt.unsaved')==b'not saved yet' and os.path.exists('gone.txt.unsaved-2'),lambda: os.listdir('.'))
try: os.waitpid(t.pid,os.WNOHANG)
except ChildProcessError: pass

write('l.txt',''.join(f'line {i}\n' for i in range(1,501)))
for a in (('+300','l.txt'),('l.txt:300',)):
    t=go(*a); ok(f'edit {" ".join(a)}',lambda: '300:1' in t.show() and 'line 300' in t.show(),lambda: t.show()); t.send(C('q')); t.end()
t=go('l.txt'); t.send(b'\x1b[<0;8;3M').send(b'\x1b[<0;8;3m'); ok('a click sets the cursor',lambda: '3:3' in t.show(),lambda: t.show())
t.send(b'\x1b[<65;8;3M'); ok('the wheel moves the view only',lambda: t.show().startswith('  4  line 4') and '3:3' in t.show(),lambda: t.show())
t.send(b'\x1b[<0;6;1M'+b'\x1b[<32;6;2M'+b'\x1b[<0;6;2m').send(b'\x7f').send(C('s'),0.2); ok('a drag selects',lambda: b'line 3\nline 5\n' in read('l.txt'),lambda: read('l.txt')[:60])
import fcntl,termios,struct
t.rows,t.cols=10,40; t.g=[[' ']*40 for _ in range(10)]; t.st=[['']*40 for _ in range(10)]; fcntl.ioctl(t.fd,termios.TIOCSWINSZ,struct.pack('HHHH',10,40,0,0)); os.kill(t.pid,signal.SIGWINCH); t.read(0.3)
ok('a new window size is followed',lambda: t.g[9][1]=='l' and 'F1 keys' in t.show(),lambda: t.show()); t.send(b'\x1bOP',0.2); ok('F1 shows the keys',lambda: 'Ctrl S' in t.show(),lambda: t.show()); t.send(b'\x1b',0.2).send(C('q')); t.end()

write('p.rs',''); t=go('p.rs'); t.send('fn x() {\r').send('say("hi")').send(C('s'),0.2)
ok('brackets and quotes come in pairs',lambda: read('p.rs')==b'fn x() {\n    say("hi")\n}',lambda: t.show())
t.send(b'\x1b[1;5F').send(C('b')); ok('Ctrl B goes to the partner',lambda: ' 1:8 ' in t.show(),lambda: t.show()); t.send(C('q')); t.end()
write('e.txt','cat 1\ncat 2\ncat 3\n'); t=go('e.txt'); t.send(C('r')).send('cat\r').send('cow'); ok('the bar tells of one at a time',lambda: 'Tab: one at a time' in t.show(),lambda: t.show())
t.send('\t').send('y'); ok('it asks at each match',lambda: 'Replace 2 of 3?' in t.show(),lambda: t.show())
t.send('n').send('y').send(C('s'),0.2); ok('and changes only those with a yes',lambda: read('e.txt')==b'cow 1\ncat 2\ncow 3\n',lambda: read('e.txt'))
t.send(C('a')); ok('the size of the selection is told',lambda: '3 lines, 6 words, 18 characters selected' in t.show(),lambda: t.show()); t.send(C('q')); t.end()

write('t.csv','name,n\nb,10\na,9\nc,-2\nab,x\n'); t=go('t.csv'); t.send('\t').send('\x1bs',0.2)
order=lambda: [l.split()[1] for l in t.show().split('\n')[1:5]]
ok('Alt S sorts a table by the column of the cursor',lambda: order()==['c','a','b','ab'],lambda: t.show())
t.send('\x1bs',0.2); ok('and once more turns it round',lambda: order()==['ab','b','a','c'],lambda: t.show())
t.send(C('u')).send('a',0.2); ok('a filter shows only some rows',lambda: '2 of 4 rows' in t.show() and [l.split()[1] for l in t.show().split('\n')[1:3]]==['ab','a'],lambda: t.show())
t.send('\r').send('Z').send('\x1b',0.2).send(C('s'),0.2); ok('the file keeps its order',lambda: read('t.csv')==b'name,n\nb,10\na,9\nc,-2\nab,Zx\n',lambda: read('t.csv')); t.send(C('q')); t.end()
write('m.md','# a\n'); t=go('m.md'); t.send(C('t')); ok('the terminal says that it has no preview',lambda: 'no preview in the terminal' in t.show(),lambda: t.show()); t.send(C('q')); t.end()

a=b'A'*3_000_000+b'\n'; b=b'B'+a; write('k.txt',a); whole=0; random.seed(3)
for i in range(12):
    write('k.txt',a); t=Term([E,'-t','k.txt'],80,24,None,D); t.read(0.15); t.send('B',0.05); os.write(t.fd,C('s')); time.sleep(random.random()*0.02); os.kill(t.pid,signal.SIGKILL); os.waitpid(t.pid,0); whole+=read('k.txt') in (a,b)
ok('a kill in the middle of a save leaves the old text or the new one',whole==12,whole)
shutil.rmtree(D)
print(f'\n{good} passed, {bad} failed'); sys.exit(bad>0)
