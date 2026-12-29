#!/usr/bin/env python3
"""Measures the window: python3 -I tests/window_speed.py <program>
Time to the window, to its first frame, from a key to its frame, and memory, with a small and a 200 MB file."""
import subprocess,os,re,statistics as st,sys,shutil,tempfile,time
HERE=os.path.dirname(os.path.abspath(__file__)); P=os.path.abspath(sys.argv[1]); S=tempfile.mkdtemp(prefix='edit-window-speed-'); big=S+'/big.log'; small=S+'/small.rs'
subprocess.run(['clang','-fobjc-arc','-dynamiclib','-framework','AppKit','-framework','QuartzCore','-framework','Metal',HERE+'/hands.m','-o',S+'/hands.dylib'],check=True,stderr=subprocess.DEVNULL)
open(small,'w').write('fn main() { println!("hello {}", 42); } // a line\n'*130)
if not os.path.exists(big):
    l=''.join(f'2026-12-29 02:{i%60:02d}:11 INFO worker {i} did some job in {i*7%991} ms and went on\n' for i in range(20000))
    n=200_000_000//len(l)+1
    with open(big,'w') as f:
        for _ in range(n): f.write(l)
def memory(pid):  # in MB; the window stays open for 2.5 s after the mark, so it is not read while it closes
    n,unit=re.search(r'Footprint: ([\d.]+) (KB|MB|GB)',subprocess.run(['footprint','-p',str(pid)],capture_output=True,text=True).stdout).groups()
    return round(float(n)*{'KB':1/1024,'MB':1,'GB':1024}[unit])
def go(f,keys=20):
    s=S+'/steps'
    open(s,'w').write('wait 900\n'+''.join(f'mark k\ntype a\nwait 180\n' for _ in range(keys))+'mark mem\nwait 2500\nkey 0 c w\nwait 100\ntype y\n')
    e={**os.environ,'DYLD_INSERT_LIBRARIES':S+'/hands.dylib','EDIT_HANDS':s,'EDIT_FRAMES':'1'}
    a=time.time(); p=subprocess.Popen([P,'-w',f],env=e,stdout=subprocess.PIPE,text=True); mem=0; k=[];w=None;first=None;frames=0;pend=None
    for l in p.stdout:
        x=l.split()
        if x[0]=='window': w=(time.time()-a)*1000
        if x[0]=='mark' and x[1]=='mem': mem=memory(p.pid)
        elif x[0]=='mark': pend=float(x[2])
        if x[0]=='frame':
            if first is None: first=(time.time()-a)*1000
            if pend is not None: k.append(float(x[1])-pend); pend=None
    p.wait(); return w,first,k,mem
for f in (small,big):
    r=[go(f,12) for _ in range(3)]
    k=sorted(sum((x[2] for x in r),[])); print(os.path.basename(f),'window ms',[round(x[0]) for x in r],'first frame ms',[round(x[1]) for x in r],'key to frame ms median',round(st.median(k),1),'most',round(k[-1],1),'memory MB',[x[3] for x in r],flush=True)
shutil.rmtree(S)
