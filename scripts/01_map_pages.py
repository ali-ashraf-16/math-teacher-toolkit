import pymupdf, json, collections
d=pymupdf.open('source/Grades_1_to_4_Math_Teacher_Master_Prep_ALL_compressed.pdf')
print(d.page_count, flush=True)
rows=[]
for i in range(d.page_count):
  p=d.load_page(i)
  t=p.get_text()
  lines=[l.strip() for l in t.split('\n') if l.strip()]
  rows.append(dict(page=i+1, nimg=len(p.get_images()), ndraw=0, chars=len(t), w=round(p.rect.width), h=round(p.rect.height), head=' | '.join(lines[:4])[:160]))
json.dump(rows, open('data/pages.json','w'), ensure_ascii=False)
print(collections.Counter((r['w'],r['h']) for r in rows))
print(collections.Counter(r['nimg'] for r in rows))
for r in rows:
  if r['page']%12==1 or r['chars']<300: print(r)
