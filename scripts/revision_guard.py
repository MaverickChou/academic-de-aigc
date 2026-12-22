"""Local English manuscript snapshot, protected-tail check and exact TXT export."""
import argparse,datetime,difflib,hashlib,json,re
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('before',type=Path);p.add_argument('after',type=Path)
p.add_argument('output',type=Path);p.add_argument('--lock');p.add_argument('--limit',type=int,default=2000)
p.add_argument('--feedback',default='Not tested')
a=p.parse_args()
old,new=[f.read_text(encoding='utf-8-sig') for f in (a.before,a.after)]
if not new.strip() or a.limit<1:raise ValueError('Empty input or invalid limit')
def tail(t):
 m=list(re.finditer('^'+re.escape(a.lock)+'$',t,re.M))
 if len(m)!=1:raise ValueError('Need one exact heading')
 return m[0].start()
if a.lock and old[tail(old):]!=new[tail(new):]:raise ValueError('Protected text changed')
parts=[]
def split(t):
 while len(t.split())>a.limit:
  end=list(re.finditer(r'\S+',t))[a.limit].start()
  cut=t.rfind('\n\n',0,end)
  cut=cut+2 if cut>=0 and t[:cut].strip() else end
  parts.append(t[:cut]);t=t[cut:]
 if t:parts.append(t)
if a.lock:split(new[:tail(new)]);split(new[tail(new):])
else:split(new)
assert ''.join(parts)==new and max(len(s.split()) for s in parts)<=a.limit
a.output.mkdir(parents=True,exist_ok=False)
for i,s in enumerate(parts,1):(a.output/f'part-{i}.txt').write_bytes(s.encode())
(a.output/'before.txt').write_bytes(a.before.read_bytes())
(a.output/'revision.diff').write_bytes(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True))).encode())
(a.output/'audit.json').write_text(json.dumps(dict(time=datetime.datetime.now().isoformat(),sha256=hashlib.sha256(new.encode()).hexdigest(),locked=a.lock,words=[len(s.split()) for s in parts],feedback=a.feedback),ensure_ascii=False),encoding='utf8')
