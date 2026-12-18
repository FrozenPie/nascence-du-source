import os,json,re,sys
from collections import Counter
ROOT=r'C:\Users\USER\.claude\projects\C--Nascence'
CUT='2026-11-29'
seen=set()
C=Counter(); ex=[]
tgt=re.compile(r'(roadmap|awaiting_evidence|skill_index)',re.I)
for dp,dn,fn in os.walk(ROOT):
  for f in fn:
    if not f.endswith('.jsonl'): continue
    p=os.path.join(dp,f); sub=dp!=ROOT
    if os.path.getmtime(p)<1.7645e9: pass
    for line in open(p,encoding='utf-8',errors='replace'):
      if 'tool_use' not in line: continue
      try: d=json.loads(line)
      except: continue
      if (d.get('timestamp') or '')<CUT or d.get('type')!='assistant': continue
      c=(d.get('message') or {}).get('content')
      if not isinstance(c,list): continue
      for b in c:
        if not isinstance(b,dict) or b.get('type')!='tool_use' or b['id'] in seen: continue
        seen.add(b['id']); inp=b.get('input') or {}; n=b.get('name'); w='sub' if sub else 'main'
        if n=='Read':
          fp=(inp.get('file_path') or '').replace('\\','/')
          m=tgt.search(fp.rsplit('/',1)[-1])
          if m and fp.lower().endswith('.md') and '/docs/' in fp.lower() and 'reviews' not in fp.lower():
            part=inp.get('limit') is not None or inp.get('offset') not in (None,0,1)
            C[('Read',m.group(1).lower(),'partial' if part else 'WHOLE',w)]+=1
          fl=fp.lower()
          if '/docs/plans/' in fl or '/docs/staged/' in fl: C[('planread',w)]+=1
        elif n in('Bash','PowerShell'):
          cmd=inp.get('command') or ''
          if 'estate.py' in cmd and re.search(r'\bget\s+(ROADMAP|AWAITING_EVIDENCE|skill_index)',cmd,re.I):
            m=re.search(r'\bget\s+(ROADMAP|AWAITING_EVIDENCE|skill_index)',cmd,re.I); C[('estate get',m.group(1).lower(),w)]+=1
          if re.search(r'(cat|type|Get-Content|head|tail|sed)\b[^|;&]*(ROADMAP|AWAITING_EVIDENCE|skill_index)',cmd,re.I) and 'estate.py' not in cmd:
            C[('shell whole-ish',w)]+=1
          if 'findings_log.py' in cmd and re.search(r'\bshow\b',cmd):
            C[('findings show',w)]+=1
            if '--full' in cmd: C[('findings show --full',w)]+=1
          if 'findings_log.py' in cmd and '--full' in cmd and not re.search(r'\bshow\b',cmd): C[('--full other',w)]+=1
for k,v in sorted(C.items(),key=str): print(k,v)
