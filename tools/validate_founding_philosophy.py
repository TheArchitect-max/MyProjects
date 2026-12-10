#!/usr/bin/env python3
"""Verify the standalone founding philosophy and its connections without changing the commercial offering."""
from pathlib import Path
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
import json,re,subprocess,sys
R=Path(__file__).resolve().parents[1]
D=Path(sys.argv[1])
BASE='https://thearchitect-max.github.io/MyProjects/'
class Page(HTMLParser):
 def __init__(self,text):
  super().__init__(convert_charrefs=True);self.links=[];self.ids=[];self.principles=[];self.canonical=[];self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if a.get('href'):self.links.append(a['href'])
  if a.get('id'):self.ids.append(a['id'])
  if 'data-philosophy-principle' in a:self.principles.append(a['data-philosophy-principle'])
  if a.get('rel')=='canonical':self.canonical.append(a['href'])
def read(p):return (R/p).read_text()
p=Page(read('philosophy.html'))
assert p.canonical==[BASE+'philosophy.html']
assert p.principles==list(map(str,range(1,8)))
assert len(p.ids)==len(set(p.ids))
assert {'main','principles','four-foundations','buyer-relevance','closing-statement'}<=set(p.ids)
for name in ['governance-framework.html','strategy.html','displays/','brand-independence.html','evidence.html','portfolio-thesis.html']:
 assert '/MyProjects/'+name in p.links,name
for name in ['strategy.html','governance-framework.html']:
 assert '/MyProjects/philosophy.html' in Page(read(name)).links,name
home=Page((D/'index.html').read_text())
assert home.ids.count('founding-philosophy')==1
assert home.links.count(BASE+'philosophy.html')>=3
assert '/MyProjects/philosophy.html' in Page(read('index.html')).links
locs=[e.text for e in ET.parse(R/'sitemap.xml').iterfind('.//{*}loc')]
assert locs.count(BASE+'philosophy.html')==1
for f in ['assets/buyer-catalogue.json','assets/buyer-dossiers.json','assets/pricing-catalogue.json','assets/portfolio-identity-ledger.json','assets/route-aliases.json','assets/portfolio-reassessment-20261107.json','assets/brand-independence.json','displays/price-reconciliation.csv']:
 assert (R/f).read_bytes()==subprocess.check_output(['git','show','b21f132ea6a888f0db4958106ecd57179274995f:'+f],cwd=R),f
# Preserve all historic individual displays, allowing only registered additions and index/sitemap updates.
extra=json.loads(read('displays/additional-assets-20261210.json'))['projects']
allowed={'displays/index.html','displays/sitemap.xml','displays/additional-assets-20261210.json'}|{f"displays/products/{a['slug']}/{name}" for a in extra for name in ['index.html','product-brief.md']}
changes=set(subprocess.check_output(['git','diff','--name-only','b21f132ea6a888f0db4958106ecd57179274995f','--','displays/'],cwd=R,text=True).splitlines())
assert changes<=allowed,changes-allowed
print(json.dumps({'status':'PASS','principles':7,'complementaryFoundations':4,'homepageNavigationAndFooter':True,'strategyAndGovernanceCrosslinks':True,'assetPriceAndBrandRecordsUnchanged':True,'historicIndividualDisplaysUnchanged':True,'registeredAdditionsOnly':True}))
