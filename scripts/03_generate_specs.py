"""Ask an AI model (Lovable AI gateway) to plan one illustrated board card per lesson -> specs/NNN.json.
Needs LOVABLE_API_KEY in env. Prompt: scripts/card_prompt.txt"""
import json, os, sys, urllib.request, concurrent.futures as cf
KEY=os.environ['LOVABLE_API_KEY']; P=open('scripts/card_prompt.txt').read()
L=json.load(open('data/lessons.json'))
def run(i):
  out=f'data/specs/{i:03d}.json'
  if os.path.exists(out): return i,'skip'
  l=L[i-1]; txt=open(f'data/lesson_text/{i:03d}.txt').read()[:60000]
  head=f"[Grade {l['grade']} · Chapter {l['chap']} {l['title']} · {l['lesson']} · {l['book']}]\n"
  body={"model":"google/gemini-3.5-flash","messages":[{"role":"user","content":P+head+txt}],"response_format":{"type":"json_object"}}
  import time
  for a in range(8):
    try:
      r=urllib.request.Request('https://ai.gateway.lovable.dev/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+KEY,'Content-Type':'application/json'})
      res=json.load(urllib.request.urlopen(r,timeout=240))
      c=res['choices'][0]['message']['content'].strip()
      if c.startswith('```'): c=c.strip('`'); c=c[c.find('{'):]
      j=json.loads(c); json.dump(j,open(out,'w'),ensure_ascii=False,indent=1); return i,'ok'
    except Exception as e:
      err=str(e); time.sleep(10*(a+1))
  return i,'fail '+err[:200]
ids=[int(x) for x in sys.argv[1:]] or range(1,len(L)+1)
with cf.ThreadPoolExecutor(3) as ex:
  for i,s in ex.map(run,ids): print(i,s,flush=True)
