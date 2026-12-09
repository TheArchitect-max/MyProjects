#!/usr/bin/env python3
"""Validate the complete dated source register and targeted buyer documents."""
from pathlib import Path
from collections import Counter
import json,subprocess
from pypdf import PdfReader
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text())
q=read('assets/portfolio-reassessment-20261107.json')['assessments'];c=read('assets/buyer-catalogue.json')['projects'];d=read('assets/buyer-dossiers.json')['projects'];a=read('audits/PORTFOLIO_MAIN_STATUS_20261210.json')
assert len(q)==len(c)==len(d)==len(a['projects'])==141
counts=Counter(x['latestMainReviewStatus'] for x in q)
assert counts==Counter({'UNCHANGED_MAIN':119,'IDENTITY_ONLY':19,'DOCUMENTATION_ONLY':1,'SOURCE_REPORTED_BOUNDED_ACCEPTANCE':1,'SOURCE_REPORTED_PRIVATE_HANDOFF':1})
assert dict(counts)==a['comparison']
byq={x['id']:x for x in q};byd={x['ref']:x for x in d}
page=(R/'source-review-20261210.html').read_text()
for x in c:
 ref=x['ref'];folder=R/'displays/products'/x['slug'];html=(folder/'index.html').read_text()
 assert byq[ref]['latestMainReviewDate']=='2026-12-10'
 assert html.count('data-main-review-20261210="'+ref+'"')==1 and ('source-review-20261210.html#'+ref) in html
 assert ('id="'+ref+'"') in page
 if ref in {'TA-IP-094','TA-IP-110','TA-IP-135'}:
  assert 'Latest source review — 10 December 2026' in html
  assert byq[ref]['developmentEvidence'] in (folder/'product-brief.md').read_text()
  assert len(PdfReader(folder/'factsheet.pdf').pages)==4
  assert byq[ref]['currentCandidateSummary']==byd[ref]['developmentEdition']
for p in ['assets/buyer-catalogue.json','assets/pricing-catalogue.json','assets/calculation-validation.json','displays/price-reconciliation.csv']:
 assert (R/p).read_bytes()==subprocess.check_output(['git','show','cd0b5109e835c6e9473906e4c0a8fdce57a4db39:'+p],cwd=R),p
assert 'source-review-20261210.html' in (R/'sitemap.xml').read_text()
assert (R/'assets/buyer-dossiers.json').read_bytes()==(R/'displays/assets/buyer-dossiers.json').read_bytes()
print(json.dumps({'status':'PASS','projects':141,'unchanged':119,'identityOnly':19,'updatedScope':3,'pricesUnchanged':True,'freshPrivateProductExecution':False}))
