import pymupdf, json, re
d=pymupdf.open('source/Grades_1_to_4_Math_Teacher_Master_Prep_ALL_compressed.pdf')
lessons=[];cur=None;grade=None
gstart={1:1,116:2,226:3,344:4}
exs=[]
for i in range(d.page_count):
  if i+1 in gstart: grade=gstart[i+1]
  t=d.load_page(i).get_text()
  m=re.search(r'(CHAPTER|UNIT) (\d+) · ([^\n]+)\n(Lessons? [^\n]+)\n(Book pp\.[^\n]+)?',t)
  if m:
    cur=dict(grade=grade,chap=m.group(2),title=m.group(3).strip(),lesson=m.group(4).strip(),book=(m.group(5) or '').strip(),start=i+1,end=i+1,ex=[])
    lessons.append(cur)
  elif cur: cur['end']=i+1
  for em in re.finditer(r'\nEx (\d+)\s*\n([^\n]{0,300})',t):
    if cur: cur['ex'].append((i+1,em.group(1),em.group(2)))
json.dump(lessons,open('data/lessons.json','w'),ensure_ascii=False)
print(len(lessons), sum(len(l['ex']) for l in lessons))
for l in lessons: print(l['grade'],l['chap'],l['title'][:30],'|',l['lesson'],l['start'],l['end'],len(l['ex']))
