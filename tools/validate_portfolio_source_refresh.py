#!/usr/bin/env python3
"""Verify the frozen 19 November bridge, all active routes and publication mirrors."""
from pathlib import Path
import csv,json,subprocess
from xml.etree import ElementTree as ET
from pypdf import PdfReader
R=Path(__file__).resolve().parents[1]
def read(path):return json.loads((R/path).read_text())
ledger=read('audits/PORTFOLIO_SOURCE_PRICE_REFRESH_20261129.json')
baseline=json.loads(subprocess.check_output(['git','show',ledger['baselineCommitSha']+':assets/pricing-catalogue.json'],cwd=R,text=True))
p=read('assets/pricing-catalogue.json')
old={a['ref']:a for a in baseline['projects']};now={a['ref']:a for a in p['projects']}
changes={a['ref']:a for a in ledger['changedProjects']}
assert len(old)==128 and len(now)==127 and set(old)-set(now)=={'TA-IP-128'} and not set(now)-set(old)
assert len(changes)==12 and sum(a['askingIncrementEUR']>0 for a in changes.values())==6
for ref,a in now.items():
 b=old[ref];c=changes.get(ref,{})
 da=c.get('askingIncrementEUR',0);dr=c.get('recreationIncrementEUR',0)
 assert a['values']['sellerAskEUR']==b['values']['sellerAskEUR']+da,ref
 assert a['values']['replacementCostEUR']==b['values']['replacementCostEUR']+dr,ref
 if not da and not dr:assert a==b,ref
 else:assert a['costBudgets'][:len(b['costBudgets'])]==b['costBudgets'],ref
 assert a['values']['sellerAskEUR']>=b['values']['sellerAskEUR']
assert sum(a['askingIncrementEUR'] for a in changes.values())==114500
assert sum(a['recreationIncrementEUR'] for a in changes.values())==388000
assert p['portfolio']['sellerAskEUR']==25959000 and p['portfolio']['replacementCostEUR']==109127500
for key in p['portfolio']:assert sum(a['values'][key] for a in now.values())==p['portfolio'][key],key
for n in ('buyer-catalogue.json','buyer-dossiers.json','pricing-catalogue.json','calculation-validation.json','evaluation-sources.json'):
 assert (R/'assets'/n).read_bytes()==(R/'displays/assets'/n).read_bytes(),n
assert read('assets/calculation-validation.json')['status']=='PASS'
catalogue=read('assets/buyer-catalogue.json')['projects']
assert {a['ref'] for a in catalogue}==set(now)
slug='art-direction-visual-design-research-framework'
assert not any((R/p).exists() for p in [f'projects/{slug}/index.html',f'displays/products/{slug}/index.html',f'displays/products/{slug}/factsheet.pdf',f'displays/products/{slug}/product-brief.md',f'interviews/{slug}/index.html',f'interviews/{slug}/transcript.json'])
for path in ['displays/index.html','interviews/index.html','portfolio-register.html','portfolio-evaluation.html','portfolio-pricing-review.html','sitemap.xml']:
 assert slug not in (R/path).read_text(),path
sitemap={e.text for e in ET.parse(R/'sitemap.xml').getroot().iter() if e.tag.endswith('loc')}
for a in catalogue:
 ref=a['ref'];assert a['profileUrl'] in sitemap and a['displayUrl'] in sitemap,ref
 assert a['askingReferenceEUR']==now[ref]['values']['sellerAskEUR'],ref
 folder=R/'displays/products'/a['slug']
 if ref in changes:
  ask=format(a['askingReferenceEUR'],',')
  html=(folder/'index.html').read_text();brief=(folder/'product-brief.md').read_text()
  assert ask in html and ask in brief,ref
  pdf='\n'.join(x.extract_text() or '' for x in PdfReader(folder/'factsheet.pdf').pages)
  assert ask in pdf,(ref,'factsheet price')
with (R/'displays/price-reconciliation.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
assert len(rows)==127 and {r['Reference'] for r in rows}==set(now)
for r in rows:
 ref=r['Reference']
 for k,v in [('Baseline_seller_ask_EUR',old[ref]['values']['sellerAskEUR']),('Current_seller_ask_EUR',now[ref]['values']['sellerAskEUR']),('Baseline_recreation_EUR',old[ref]['values']['replacementCostEUR']),('Current_recreation_EUR',now[ref]['values']['replacementCostEUR'])]:assert int(r[k])==v,(ref,k)
print(json.dumps({'status':'PASS','retainedAssets':127,'repricedAssets':6,'changedSourceSituations':12,'retiredRoutesAbsent':True,'priceBridgeEUR':{'asking':114500,'recreation':388000},'staticPublicationsChecked':True}))
