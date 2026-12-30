#!/usr/bin/env python3
"""Measures the built program: python3 -I tests/speed.py <edit> [more editors with their options, each one argument]
Time to the first text on the screen, time from a key to its letter, memory."""
import os,sys,pty,time,select,struct,fcntl,termios,signal,tempfile,shutil,json,subprocess,statistics as st
E=[a.split() for a in sys.argv[1:]]
for c in E:  # the measure works in a folder of its own
    if os.path.exists(c[0]): c[0]=os.path.abspath(c[0])
    # Without -t it would open a window for each round.
    if os.path.basename(c[0]).startswith('edit') and '-t' not in c: c.insert(1,'-t')
D=tempfile.mkdtemp(prefix='edit-speed-'); os.chdir(D)
def run(cmd,mark,keys=(),limit=20):
    r,w=os.pipe(); pid,fd=pty.fork()
    if pid==0:
        fcntl.ioctl(0,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
        e=dict(os.environ,TERM='xterm-256color'); os.write(w,struct.pack('d',time.perf_counter())); os.execvpe(cmd[0],cmd,e)
    t0=struct.unpack('d',os.read(r,8))[0]; os.close(r); os.close(w)
    def wait(m,t0):
        b=b''
        while time.perf_counter()-t0<limit:
            if select.select([fd],[],[],0.5)[0]:
                b+=os.read(fd,1<<16)
                if m in b: return (time.perf_counter()-t0)*1000
        return None
    first=wait(mark,t0); out=[]
    def quiet():
        while select.select([fd],[],[],0.12)[0]: os.read(fd,1<<16)
    quiet()
    for k,m in keys:
        t=time.perf_counter(); os.write(fd,k); out.append(wait(m,t)); quiet()
    mem=int(subprocess.run(['ps','-o','rss=','-p',str(pid)],capture_output=True,text=True).stdout or 0)/1024
    os.kill(pid,signal.SIGKILL); os.waitpid(pid,0); os.close(fd)
    return first,out,mem
open('small.py','w').write('# FIRSTLINE\n'+''.join(f'def f{i}(a):\n    return a + {i}  # note\n' for i in range(400)))
with open('big.log','w') as f:
    f.write('FIRSTLINE\n'); block=''.join(f'2026-12-29 01:00:{i%60:02d} INFO worker {i} did its part of the work in {i*7%900} ms\n' for i in range(20000))
    while f.tell()<200_000_000: f.write(block)
    f.write('LASTLINE\n')
open('one.json','w').write('{"FIRSTLINE":['+','.join(json.dumps({"id":i,"name":f"item {i}","ok":True}) for i in range(230000))+']}')
sz={n:os.path.getsize(n)/1e6 for n in ('small.py','big.log','one.json')}
f=lambda v:'none' if v is None else f'{v:.1f}'
for c in E:
    n=os.path.basename(c[0]); own=n.startswith('edit')
    a=[run(c+['small.py'],b'FIRSTLINE')[0] for _ in range(12)]
    print(f'{n:5} small file, {sz["small.py"]:.2f} MB: first text after {st.median(a):.1f} ms (middle of 12), slowest {max(a):.1f}')
    if own:
        k=[(ch.encode(),ch.encode()) for ch in 'qzwvkj'*4]; _,o,m=run(c+['small.py'],b'FIRSTLINE',k)
        print(f'      key to letter {st.median(o):.2f} ms, slowest {max(o):.2f}; memory {m:.0f} MB')
    b=[run(c+['big.log'],b'FIRSTLINE')[0] for _ in range(3)]
    ks=[(b'\x1b[1;5F',b'LASTLINE'),(b'Q',b'Q'),(b'\x06LASTL',b'Match 1 of 1')] if own else []
    x,o,m=run(c+['big.log'],b'FIRSTLINE',ks)
    print(f'      {sz["big.log"]:.0f} MB log: first text after {f(min(b))} ms (best of 3); memory {m:.0f} MB'+(f'; go to the end {f(o[0])}, type there {f(o[1])}, find across it {f(o[2])} ms' if own else ''))
    x,o,m=run(c+['one.json'],b'FIRSTLINE',[(b'\x1b[1;5F',b']}' ),(b'Q',b'Q'),(b'\x7f',b'}'),(b'\x1b[106;5u',b'Laid out')] if own else [])
    print(f'      {sz["one.json"]:.0f} MB JSON in one line: first text after {f(x)} ms; memory {m:.0f} MB'+(f'; end {f(o[0])}, type {f(o[1])}, lay out {f(o[3])} ms' if own else ''))
shutil.rmtree(D)
