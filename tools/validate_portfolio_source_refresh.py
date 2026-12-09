#!/usr/bin/env python3
"""Independent reconciliation of the December scope inputs and published static records."""
from pathlib import Path
import csv,json,subprocess
from xml.etree import ElementTree as ET
from pypdf import PdfReader
R=Path(__file__).resolve().parents[1]
def read(path):return json.loads((R/path).read_text())
ledger=read('audits/PORTFOLIO_SOURCE_PRICE_REFRESH_20261209.json')
base=json.loads(subprocess.check_output(['git','show',ledger['baselineCommitSha']+':assets/pricing-catalogue.json'],cwd=R,text=True))
p=read('assets/pricing-catalogue.json')
old={a['ref']:a for a in base['projects']};now={a['ref']:a for a in p['projects']}
changes={a['ref']:a for a in ledger['changedProjects']}
assert len(old)==127 and len(now)==141 and not set(old)-set(now)
assert set(now)-set(old)=={f'TA-IP-{i}' for i in range(129,143)} and 'TA-IP-128' not in now
for ref,a in now.items():
 b=old.get(ref);c=changes.get(ref,{})
 va=b['values']['sellerAskEUR'] if b else 0;vr=b['values']['replacementCostEUR'] if b else 0
 da=c.get('askingIncrementEUR',0);dr=c.get('recreationIncrementEUR',0)
 assert a['values']['sellerAskEUR']==va+da,ref
 assert a['values']['replacementCostEUR']==vr+dr,ref
 original=b['costBudgets'] if b else []
 assert a['costBudgets'][:len(original)]==original,ref
 additions=a['costBudgets'][len(original):]
 assert additions==c.get('additionalWork',[]),ref
 k=vr;ask=0
 for work in additions:
  h=sum(x['lowEffortHours'] for x in work['workPackages'])
  cost=(h*94*115//50000)*500
  assert h==work['assumedHours'] and cost==work['adoptedRecreationIncrementEUR'],ref
  assert work['previousRecreationCostEUR']==k,ref
  k+=cost;ask+=(cost*30//50000)*500
  assert work['currentRecreationCostEUR']==k,ref
 assert k==vr+dr and ask==da,ref
assert sum(a['askingIncrementEUR'] for a in changes.values())==243500
assert sum(a['recreationIncrementEUR'] for a in changes.values())==827000
assert p['portfolio']['sellerAskEUR']==26202500 and p['portfolio']['replacementCostEUR']==109954500
for key in p['portfolio']:assert sum(a['values'][key] for a in now.values())==p['portfolio'][key],key
for n in ('buyer-catalogue.json','buyer-dossiers.json','pricing-catalogue.json','calculation-validation.json','evaluation-sources.json'):
 assert (R/'assets'/n).read_bytes()==(R/'displays/assets'/n).read_bytes(),n
assert read('assets/calculation-validation.json')['status']=='PASS'
catalogue=read('assets/buyer-catalogue.json')['projects']
assert {a['ref'] for a in catalogue}==set(now)
q=read('assets/portfolio-reassessment-20261107.json')['assessments']
assert len({r['sourceRepositoryNumericId'] for r in q})==141
assert {r['id'] for r in q}==set(now)
assert all(r['functionalReexecution']=='NOT_RUN' for r in q)
sitemap={e.text for e in ET.parse(R/'sitemap.xml').getroot().iter() if e.tag.endswith('loc')}
for a in catalogue:
 ref=a['ref'];assert a['profileUrl'] in sitemap and a['displayUrl'] in sitemap,ref
 assert a['askingReferenceEUR']==now[ref]['values']['sellerAskEUR'],ref
 assert (R/'projects'/a['slug']/'index.html').is_file(),ref
 folder=R/'displays/products'/a['slug'];ask=format(a['askingReferenceEUR'],',')
 html=(folder/'index.html').read_text();brief=(folder/'product-brief.md').read_text()
 assert ask in html and ask in brief,ref
 pdf='\n'.join(x.extract_text() or '' for x in PdfReader(folder/'factsheet.pdf').pages)
 assert ask in pdf,(ref,'factsheet price')
with (R/'displays/price-reconciliation.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
assert len(rows)==141 and {r['Reference'] for r in rows}==set(now)
for r in rows:
 ref=r['Reference'];b=old.get(ref,{'values':{'sellerAskEUR':0,'replacementCostEUR':0}})
 for k,v in [('Baseline_seller_ask_EUR',b['values']['sellerAskEUR']),('Current_seller_ask_EUR',now[ref]['values']['sellerAskEUR']),('Baseline_recreation_EUR',b['values']['replacementCostEUR']),('Current_recreation_EUR',now[ref]['values']['replacementCostEUR'])]:assert int(r[k])==v,(ref,k)
print(json.dumps({'status':'PASS','retainedAssets':127,'newPrivateAssets':14,'total':141,'priceBridgeEUR':{'asking':243500,'recreation':827000},'staticPublicationsChecked':True}))
