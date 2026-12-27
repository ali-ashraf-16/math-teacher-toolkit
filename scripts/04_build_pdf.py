"""Render every card and insert it right after its lesson; rebuild bookmarks. Output: output/...Illustrated.pdf"""
import json, os, sys, pymupdf
sys.path.insert(0,os.path.dirname(__file__))
import render_card
SRC='source/Grades_1_to_4_Math_Teacher_Master_Prep_ALL_compressed.pdf'
OUT='output/Grades_1_to_4_Math_Teacher_Master_Prep_ILLUSTRATED.pdf'
L=json.load(open('data/lessons.json')); os.makedirs('output/cards',exist_ok=True)
report=[]
for i,l in enumerate(L,1):
    sp=f'data/specs/{i:03d}.json'; cp=f'output/cards/card_{i:03d}.pdf'
    if not os.path.exists(sp): report.append((i,'NO SPEC')); continue
    if not os.path.exists(cp) or '--force' in sys.argv:
        render_card.render(json.load(open(sp)),l,cp,i)
    report.append((i,'ok'))
src=pymupdf.open(SRC); out=pymupdf.open(SRC)
for l in L:  # a lesson never runs into the next grade's cover pages
    for g in (116,226,344):
        if l['start']<g<=l['end']: l['end']=g-1
# insert cards from the back so earlier page numbers stay valid
have=[i for i,l in enumerate(L,1) if os.path.exists(f'output/cards/card_{i:03d}.pdf')]
for i in sorted(have,reverse=True):
    out.insert_pdf(pymupdf.open(f'output/cards/card_{i:03d}.pdf'),start_at=L[i-1]['end'])
# bookmarks
toc=[]; shift=0; gstart={1:1,116:2,226:3,344:4}; hs=set(have)
for i,l in enumerate(L,1):
    for g,gn in gstart.items():
        if g<=l['start'] and not any(t[1]==f"Grade {gn} (Term 1)" for t in toc): toc.append([1,f"Grade {gn} (Term 1)",g+shift])
    toc.append([2,f"Ch {l['chap']} · {l['title'].title()} — {l['lesson']}",l['start']+shift])
    if i in hs:
        toc.append([3,f"Illustrated Board Card {i:03d}",l['end']+shift+1]); shift+=1
out.set_toc(toc)
out.subset_fonts()  # keeps the file under GitHub API upload size
out.save(OUT,garbage=4,deflate=True,deflate_fonts=True,use_objstms=1)
print('pages',out.page_count,'cards',sum(1 for r in report if r[1]=='ok'),'missing',[r for r in report if r[1]!='ok'])
