"""Runs edit in a pseudo-terminal and keeps a small model of its screen.
Usage: import and use Term(cmd, cols, rows)."""
import os,pty,select,time,struct,fcntl,termios,re,signal
class Term:
    def __init__(s,cmd,cols=80,rows=24,env=None,cwd=None):
        s.cols,s.rows=cols,rows; s.raw=b''; s.out=0; s.dead=False
        s.t0=time.perf_counter()
        pid,fd=pty.fork()
        if pid==0:
            if cwd: os.chdir(cwd)
            e={**os.environ,'TERM':'xterm-256color','COLORTERM':'truecolor',**(env or {})}
            for k in ('TMUX','STY','TERM_PROGRAM','SSH_CONNECTION'): e.pop(k,None)
            time.sleep(0.05)
            os.execve(cmd[0],cmd,e)
        s.pid,s.fd=pid,fd
        fcntl.ioctl(fd,termios.TIOCSWINSZ,struct.pack('HHHH',rows,cols,0,0))
        s.g=[[' ']*cols for _ in range(rows)]; s.st=[['']*cols for _ in range(rows)]
        s.x=s.y=0; s.sgr=''; s.buf=''; s.cur=True
    def read(s,quiet=0.05,most=5):
        end=time.perf_counter()+most; first=None
        while time.perf_counter()<end:
            r,_,_=select.select([s.fd],[],[],quiet)
            if not r: break
            try: d=os.read(s.fd,1<<20)
            except OSError: s.dead=True; break
            if not d: break
            if first is None: first=time.perf_counter()
            s.last=time.perf_counter(); s.raw+=d; s.out+=len(d); s.feed(d.decode('utf8','ignore'))
        return first
    def ready(s,quiet=0.25,most=20):
        """Waits for the first picture. A key before it goes to the terminal, which keeps Ctrl S for itself."""
        end=time.perf_counter()+most
        while not s.out and not s.dead and time.perf_counter()<end: s.read(0.05)
        s.read(quiet); return s
    def send(s,b,quiet=0.05):
        if isinstance(b,str): b=b.encode()
        i=0
        while i<len(b):
            _,w,_=select.select([s.fd],[s.fd],[],1)
            r,_,_=select.select([s.fd],[],[],0)
            if r: s.read(0.0)
            if w: i+=os.write(s.fd,b[i:i+1024])
        s.read(quiet); return s
    def feed(s,t):
        s.buf+=t
        pat=re.compile(r'\x1b\[([0-9;:?<>=]*)([ !"$\']*)([@-~])|\x1b[\]P_^X].*?(?:\x07|\x1b\\)|\x1b[()][0-9A-Za-z]|\x1b[=>78DEHMc]|([^\x1b])',re.S)
        i=0
        while i<len(s.buf):
            m=pat.match(s.buf,i)
            if not m:
                if len(s.buf)-i<4096: break
                i+=1; continue
            i=m.end()
            c=m.group(4)
            if c is not None:
                if c=='\r': s.x=0
                elif c=='\n': s.y=min(s.rows-1,s.y+1)
                elif c=='\b': s.x=max(0,s.x-1)
                elif ord(c)>=32:
                    import unicodedata
                    w=0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in 'WF' else 1
                    if w and s.y<s.rows and s.x<s.cols:
                        s.g[s.y][s.x]=c; s.st[s.y][s.x]=s.sgr
                        if w==2 and s.x+1<s.cols: s.g[s.y][s.x+1]=''
                        s.x+=w
                continue
            f=m.group(3)
            if f is None: continue
            a=m.group(1); n=[int(v) if v.isdigit() else 0 for v in a.split(';')] if a and a[0] not in '?<>=' else [0]
            k=max(1,n[0])
            if f in 'Hf': s.y=min(s.rows,k)-1; s.x=min(s.cols,max(1,n[1]) if len(n)>1 else 1)-1
            elif f=='A': s.y=max(0,s.y-k)
            elif f=='B': s.y=min(s.rows-1,s.y+k)
            elif f=='C': s.x=min(s.cols-1,s.x+k)
            elif f=='D': s.x=max(0,s.x-k)
            elif f=='G': s.x=k-1
            elif f=='d': s.y=k-1
            elif f=='K':
                r=range(s.x,s.cols) if n[0]==0 else range(0,s.x+1) if n[0]==1 else range(s.cols)
                for x in r: s.g[s.y][x]=' '; s.st[s.y][x]=s.sgr
            elif f=='X':
                for x in range(s.x,min(s.cols,s.x+k)): s.g[s.y][x]=' '; s.st[s.y][x]=s.sgr
            elif f=='J':
                for y in range(s.rows if n[0]>=2 else 0): s.g[y]=[' ']*s.cols; s.st[y]=['']*s.cols
                if n[0]==0:
                    for y in range(s.y,s.rows):
                        for x in range(s.x if y==s.y else 0,s.cols): s.g[y][x]=' '; s.st[y][x]=''
            elif f=='r': s.top=k-1; s.bot=(n[1] if len(n)>1 and n[1] else s.rows)-1; s.x=s.y=0
            elif f in 'STLM' and not a.startswith(('?','>','<')):
                lo=s.y if f in 'LM' else getattr(s,'top',0); hi=min(s.rows-1,getattr(s,'bot',s.rows-1))
                for _ in range(min(k,hi-lo+1)):
                    for q,e in ((s.g,' '),(s.st,'')):
                        if f in 'SM': q.pop(lo); q.insert(hi,[e]*s.cols)
                        else: q.pop(hi); q.insert(lo,[e]*s.cols)
            elif f=='b':
                for x in range(s.x,min(s.cols,s.x+k)): s.g[s.y][x]=s.g[s.y][s.x-1]; s.st[s.y][x]=s.sgr
                s.x+=k
            elif f=='m': s.sgr=a if a not in('','0') else ''
            elif f in 'hl' and a=='?25': s.cur=f=='h'
        s.buf=s.buf[i:]
    def show(s): return '\n'.join(''.join(r).rstrip() for r in s.g)+f'\n[cursor {s.x},{s.y} {"seen" if s.cur else "hidden"}]'
    def end(s,wait=2):
        t=time.time()
        while time.time()-t<wait:
            p,st=os.waitpid(s.pid,os.WNOHANG)
            if p: return (-os.WTERMSIG(st) if os.WIFSIGNALED(st) else os.WEXITSTATUS(st))
            s.read(0.01)
        os.kill(s.pid,signal.SIGKILL); os.waitpid(s.pid,0); return 'did not leave'
