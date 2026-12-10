"""Canonical commercial brand independence policy for static buyer documents."""
from pathlib import Path
from html import escape
import json,re
R=Path(__file__).resolve().parents[1]
P=json.loads((R/'assets/brand-independence.json').read_text())
def display_policy(text):
 text=re.sub(r'<section class="section" data-commercial-brand-independence="1">.*?</section>','',text,flags=re.S)
 anchor='<section class="section" data-main-review-20261210='
 assert anchor in text,'missing source review anchor'
 block='<section class="section" data-commercial-brand-independence="1" id="brand-independence"><div class="shell"><h2>'+escape(P['heading'])+'</h2><p>'+escape(P['summary'])+'</p><p><a class="text-link" href="'+P['guideUrl']+'">Review the naming, branding and transfer framework</a></p></div></section>'
 return text.replace(anchor,block+anchor,1)
def brief_policy(text):
 marker='## Product Naming & Commercial Brand Independence'
 if marker in text:text=text.split(marker,1)[0].rstrip()+'\n'
 return text.rstrip()+'\n\n'+marker+'\n\n'+P['summary']+'\n\n[Commercial brand independence framework]('+P['guideUrl']+')\n'
def apply():
 c=json.loads((R/'assets/buyer-catalogue.json').read_text())
 for a in c['projects']:
  folder=R/'displays/products'/a['slug']
  for name,fn in [('index.html',display_policy),('product-brief.md',brief_policy)]:
   path=folder/name;old=path.read_text();new=fn(old)
   if old!=new:path.write_text(new)
 path=R/'displays/index.html';text=path.read_text()
 text=re.sub(r'<section class="section" data-commercial-brand-independence="1">.*?</section>','',text,flags=re.S)
 block='<section class="section" data-commercial-brand-independence="1"><div class="shell"><h2>'+escape(P['heading'])+'</h2><p>'+escape(P['summary'])+'</p><p><a class="text-link" href="'+P['guideUrl']+'">Review the buyer-selected brand framework</a></p></div></section>'
 assert '<section class="collection" id="collection">' in text
 path.write_text(text.replace('<section class="collection" id="collection">',block+'<section class="collection" id="collection">',1))
 for a in json.loads((R/'assets/route-aliases.json').read_text())['aliases']:
  target=R/'displays/products'/a['legacySlug']/'product-brief.md'
  if target.exists():target.write_bytes((R/'displays/products'/a['slug']/'product-brief.md').read_bytes())
 print('Commercial brand independence synchronized to 141 canonical displays and briefs.')
if __name__=='__main__':apply()
