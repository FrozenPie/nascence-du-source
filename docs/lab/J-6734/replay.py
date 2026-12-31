import json,re,time,urllib.request,os
SRC='C:/Nascence/data/_lab/J-6435/cases.json'; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'results.jsonl')
ASK='Where are you just now?'
cases=json.load(open(SRC,encoding='utf-8'))
for c in cases:
    m=c['msg']; u=c['user']; assert u.count(m)>=1
    u=u.replace(m,ASK)
    u=re.sub(r'(Active task: )'+re.escape(m[:60])+r'.*?( — done when)',lambda g:g[1]+ASK+g[2],u,flags=re.S)
    assert m[:60] not in u; c['user']=u
done={(j['case'],j['rep']) for j in map(json.loads,open(OUT,encoding='utf-8'))} if os.path.exists(OUT) else set()
END=time.time()+20*60
for rep in range(3):
    for c in cases:
        if (c['case'],rep) in done: continue
        assert time.time()<END,'time cap'
        body=dict(model='qwen3.5:9b',messages=[{'role':'system','content':c['sys']},{'role':'user','content':c['user']}],max_tokens=900,temperature=0.4,stream=False,chat_template_kwargs={'enable_thinking':False},response_format={'type':'json_object'})
        t=time.time()
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request('http://127.0.0.1:11433/v1/chat/completions',json.dumps(body).encode(),{'Content-Type':'application/json'}),timeout=180))
            out=d['choices'][0]['message']['content']
        except Exception as ex: out='ERR '+str(ex)
        open(OUT,'a',encoding='utf-8').write(json.dumps(dict(case=c['case'],rep=rep,P=c['P'],R=c['R'],out=out,s=round(time.time()-t,1)),ensure_ascii=False)+'\n')
        print(c['case'],rep,round(time.time()-t,1),flush=True)
