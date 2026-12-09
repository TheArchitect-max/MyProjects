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


# Identity-specific regression: current source registration evidence, canonical names,
# price record links, presentation metadata, briefs, PDF labels, and CSV all agree.
from html.parser import HTMLParser
class IdentityMeta(HTMLParser):
 def __init__(self):
  super().__init__();self.meta={}
 def handle_starttag(self,tag,attrs):
  if tag=='meta':
   a=dict(attrs)
   if 'name' in a:self.meta[a['name']]=a.get('content')
identity=read('assets/portfolio-identity-ledger.json')
audit=read('audits/ASSET_IDENTITY_VERIFICATION_20261209.json')
li={a['id']:a for a in identity['assets']}
qr={a['id']:a for a in q}
mp={a['ref']:a for a in read('displays/project-map.json')['projects']}
fr={a['id']:a for a in read('assets/pricing-review-20261108.json')['projects']}
with (R/'displays/identity-register.csv').open(encoding='utf-8-sig',newline='') as f:
 ci={a['Asset_ID']:a for a in csv.DictReader(f)}
assert set(li)==set(qr)==set(mp)==set(fr)==set(ci)==set(now)==set(audit['verifiedRefs'])
assert len(li)==len({a['alias'].casefold() for a in li.values()})==141
assert identity['inventory']['verifiedSourceIdentities']==141 and identity['inventory']['provisionalPortfolioIdentities']==0
assert all(a['identityVerified'] is True for a in li.values())
assert all(a['sourceIdentity']=='PASS' for a in q)
assert all(a['sourceIdentityStatus']=='PASS' for a in fr.values())
assert audit['summary']['sourceIdentityMatches']==141 and audit['summary']['provisional']==0
assert len(audit['newRegistrations'])==20 and all(a['status']=='PASS' and a['changedFile']=='ASSET_IDENTITY.json' for a in audit['newRegistrations'])
assert 'TA-IP-128' not in li
for a in catalogue:
 ref=a['ref'];alias=a['referenceName'];title=a['title']
 assert li[ref]['alias']==qr[ref]['alias']==mp[ref]['referenceName']==fr[ref]['alias']==ci[ref]['Feminine_name']==alias,ref
 assert li[ref]['title']==qr[ref]['title']==mp[ref]['title']==fr[ref]['title']==ci[ref]['Canonical_project_title']==title,ref
 assert li[ref]['profileUrl']==mp[ref]['profileUrl']==fr[ref]['profileUrl']==ci[ref]['Asset_dossier']==a['profileUrl'],ref
 assert li[ref]['displayUrl']==mp[ref]['url']==fr[ref]['displayUrl']==ci[ref]['Project_display']==a['displayUrl'],ref
 folder=R/'displays/products'/a['slug']
 parser=IdentityMeta();parser.feed((folder/'index.html').read_text())
 assert parser.meta['asset-reference']==ref and parser.meta['asset-alias']==alias and parser.meta['asset-dossier']==a['profileUrl'],ref
 assert f'{ref} | Reference name: {alias}' in (folder/'product-brief.md').read_text(),ref
 first=PdfReader(folder/'factsheet.pdf').pages[0].extract_text() or ''
 assert ref in first and alias in first,ref
assert (R/'portfolio-pricing-review.html').read_text().count('Source ID verified')==141
assert '141 PASS / 0 provisional' in (R/'portfolio-evaluation.html').read_text()
assert 'No provisional IDs remain.' in (R/'portfolio-register.html').read_text()
assert 'reused.length-1]' not in (R/'assets/im.js').read_text()
# Pricing remains byte-identical to the validated source-price publication.
for fn in ['assets/pricing-catalogue.json','assets/buyer-catalogue.json','assets/calculation-validation.json','displays/price-reconciliation.csv']:
 before=subprocess.check_output(['git','show',audit['websiteBaselineCommit']+':'+fn],cwd=R)
 assert before==(R/fn).read_bytes(),fn
print(json.dumps({'status':'PASS','sourceIdentitiesRecorded':141,'uniqueFeminineAliases':141,'identityPublicationRecords':141,'identityPDFsChecked':141,'pricesUnchanged':True}))
