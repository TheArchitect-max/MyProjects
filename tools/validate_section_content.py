#!/usr/bin/env python3
"""Check section-level content against the canonical catalogue and dated evidence."""
from pathlib import Path
from html.parser import HTMLParser
from html import unescape
from collections import Counter
import json,re,csv,sys,subprocess
from decimal import Decimal
from pypdf import PdfReader
from build_project_disciplines import build_project_disciplines
R=Path(__file__).resolve().parents[1]
D=Path(sys.argv[1])
def read(p):return json.loads((R/p).read_text())
def norm(s):return ' '.join(unescape(str(s)).split())
class Text(HTMLParser):
 def __init__(self,s):
  super().__init__(convert_charrefs=True);self.words=[];self.attrs=[];self.skip=0;self.feed(s)
 def handle_starttag(self,t,a):
  self.attrs.append((t,dict(a)))
  if t in ('style','script'):self.skip+=1
 def handle_endtag(self,t):
  if t in ('style','script') and self.skip:self.skip-=1
 def handle_data(self,s):
  if not self.skip:self.words.append(s)
def visible(p):return norm(' '.join(Text(p.read_text()).words))
errors=[]
def must(text,values,context):
 for value in values:
  if norm(value) not in text:errors.append((context,str(value)[:200]))
def formatted(n):return f'{n:,}'
c=read('assets/buyer-catalogue.json');d=read('assets/buyer-dossiers.json');p=read('assets/pricing-catalogue.json');q=read('assets/portfolio-reassessment-20261107.json');status=read('audits/PORTFOLIO_MAIN_STATUS_20261210.json');apps=read('assets/application-combinations-v2.json');s=read('assets/evaluation-sources.json');m=read('assets/musk-opportunities.json')
projects=c['projects'];P={x['ref']:x for x in p['projects']};V={x['ref']:x for x in d['projects']};Q={x['id']:x for x in q['assessments']}
assert len(projects)==141 and len(P)==len(V)==len(Q)==141
assert Counter(a['maturity'] for a in projects)=={'Developed software':60,'Prototype':58,'Research software':23}
assert Counter(a['transferPosition'] for a in V.values())=={'Conditional handover':111,'Scope closure required':28,'Rights and staging review required':1,'Rights and handover review required':1}
assert len(apps['connections'])==37 and len({m['ref'] for c in apps['connections'] for m in c['members']})==84
assert len({m['ref'] for c in m['workstreams'] for m in c['members']})==26
assert sum(p['methodology']['reassessment']['budgetCoverage'].values())==141
ask=sum(x['values']['sellerAskEUR'] for x in P.values());recreation=sum(x['values']['replacementCostEUR'] for x in P.values());package=ask*90//100
assert (ask,recreation,package)==(26202500,109954500,23582250)
assert p['displayCurrency']['rate']==1.0968 and p['displayCurrency']['date']=='2026-11-18'
# All rendered section routes are individually checked, not just their presence.
routes={
'index.html':['A Philosophy of Self-Determination','Build technology first. Deploy capital selectively.','Our Commitment to Complete Product Realization',formatted(ask),formatted(recreation),formatted(package),'Confidential diligence by agreement'],
'portfolio-thesis.html':['141','143','2','conditional future','Legal'],
'professional-services.html':['€200/hour','€250–€350/hour','indicative commercial offers','extent owned or controlled','This page does not submit inquiries'],
'portfolio.html':['141','Business relevance first','potential acquirers'],
'buyers.html':['potential fit','not identify existing customers'],
'assurance.html':['Project evidence and conditions','Grade definitions','141'],
'proof.html':['Run calculation checks','Matching arithmetic does not establish a market transaction value'],
'valuation.html':[formatted(ask),formatted(recreation),formatted(package),'45','59','37','Market value has not been independently established'],
'sources.html':['14 external references','18 November 2026 Eurosystem reference','1.0968','not a live quote'],
'evidence.html':['Technical evidence','Rights and components','Security and privacy','Delivery and acceptance'],
'transfer.html':['First-party rights','Third-party obligations','Recipient acceptance','Separately scoped work'],
'transaction.html':['Confidentiality and diligence scope','Definitive agreement','Closing confirmation'],
'acquisition.html':[formatted(package),'non-binding','does not transmit an enquiry'],
'identities.html':['141 distinct asset identities','retired TA-IP-128','9 December 2026'],
'acquisition-dossier/index.html':['Controlled acquisition review','Rights and components','Sources and attribution'],
'contribution.html':['Entirely voluntary','No equity','does not connect to a wallet or process transactions'],
'policy.html':['without its recovery key','browser-local preferences','No enquiry transmission'],
'notice.html':['to the extent owned or controlled','Third-party materials and trademarks retain their own rights'],
'commercialization.html':['intended fit','not existing customers'],
'connections.html':['37','84','acquisition-planning proposals','standalone asset'],
'musk.html':['Engineering ambition for demanding technological environments','Discounted buyer benefit less integration cost','negative purchase price','not a certified market valuation','26 distinct assets','Price inputs: 2026-12-09']
}
results=[]
for route,terms in routes.items():
 path=D/route;assert path.is_file(),route
 text=visible(path)
 for term in terms:
  if norm(term).casefold() not in text.casefold():errors.append((route,term))
 results.append({'route':route,'checks':len(terms),'status':'PASS'})
build_project_disciplines(R, check=True)
static={
'project-disciplines.html':['Project disciplines.','Registered projects','Disciplines','Existing acquisition dossiers','Additional registered assets'],
'philosophy.html':['Self-Determination','Intellectual Independence','Architecture of Becoming','Creation Beyond Circumstance','Freedom from External Definition','Purpose Beyond Recognition','The Unfinished Architecture','Philosophy is not proof of performance.','Your past does not have to determine the architecture of your future.'],
'brand-independence.html':['One technology. Distinct identity layers.','Historical asset identity','no domain availability','No automatic rename capability','Rebranding is not included'],
'strategy.html':['Existing technology. Confidential know-how.','Technology and application','Evidence and maturity','Intellectual property and rights','Commercial opportunity','not an offer of securities','encrypted acquisition archive'],
'source-review-20261210.html':['119 unchanged main heads','19 identity-only changes','three documentary or engineering scope updates','Open candidates have not been exhaustively re-reviewed'],
'portfolio-register.html':['146 distinct identified assets','No provisional IDs remain','TA-IP-128 is retired'],
'portfolio-evaluation.html':['60 labelled developed software','58 labelled prototypes','23 labelled research software','NOT RUN / NOT VERIFIED'],
'portfolio-pricing-review.html':[formatted(ask),formatted(recreation),formatted(package),'30% of the adopted incremental recreation cost','45 full scoped budgets','59 partial scoped budgets','37 retained estimates','not their current operating status','140,859','1,690,308'],
'interviews/index.html':['6 published interviews','additional interviews are not yet published'],
'displays/index.html':['146 individual project presentations','146 REGISTERED PROJECTS','TA-IP-143','TA-IP-144','TA-IP-145','TA-IP-146','TA-IP-147'],
'new-assets.html':['Open the complete project collection']
}
for route,terms in static.items():
 must(visible(R/route),terms,route);results.append({'route':route,'checks':len(terms),'status':'PASS'})
# Content parity across every canonical product profile/display and downloads.
checks=0
for a in projects:
 ref=a['ref'];v=V[ref];x=Q[ref];price=P[ref];folder=R/'displays/products'/a['slug']
 display=visible(folder/'index.html');profile=visible(D/'projects'/a['slug']/'index.html');brief=norm((folder/'product-brief.md').read_text())
 expected=[ref,a['referenceName'],a['title'],a['summary'],a['overview'],a['maturity'],*a['potentialBuyers'],*a['capabilities'],*a['outputTypes'],*a['materialBoundaries'],v['version'],v['offeredEdition'],*v['sellerConditions'],*v['qualificationObjectives'],*v['buyerConditions'],v['rightsPosition']]
 for label,text in [('profile',profile),('display',display)]:
  must(text,expected,ref+' '+label);must(text,[x['latestMainReviewLabel']],ref+' '+label+' status')
 # Brief and PDF deliberately retain the dated priced assessment; no false new execution claim.
 must(brief,[ref,a['referenceName'],a['overview'],*a['potentialBuyers'],*a['capabilities'],*a['outputTypes'],*a['materialBoundaries'],v['version'],v['offeredEdition'],*v['sellerConditions'],*v['qualificationObjectives'],*v['buyerConditions'],v['rightsPosition']],ref+' brief')
 pdf=PdfReader(folder/'factsheet.pdf');assert len(pdf.pages)==4,ref
 pdftext=norm(' '.join(page.extract_text() or '' for page in pdf.pages))
 must(pdftext,[ref,a['referenceName'],v['version'],formatted(price['values']['sellerAskEUR']),formatted(price['values']['replacementCostEUR'])],ref+' PDF')
 for f in p['fields']:
  key=f['key'];val=price['values'][key];usd=price['valuesUSD'][key.replace('EUR','USD')]
  for label,text in [('profile',profile),('display',display),('brief',brief),('pdf',pdftext)]:
   must(text,[formatted(val),formatted(usd)],ref+' '+label+' '+key)
 checks+=len(expected)*2+2+16*4
# Verify actual register rows and explicitly dated archive scope; no new transcript is fabricated.
assert len(status['projects'])==141 and all(z['summary']==Q[z['ref']]['latestMainReviewLabel'] for z in status['projects'])
assert len(list((R/'interviews').glob('*/transcript.json')))==7
manifest=read('acquisition-dossier/archive-manifest.json');assert manifest['recoveryKeyIncluded'] is False
base='7c00edfd2d1ab9c41babe8b9ea4114d1ebfb6e93'
for file in ['assets/buyer-catalogue.json','assets/buyer-dossiers.json','assets/pricing-catalogue.json','assets/portfolio-identity-ledger.json','assets/portfolio-reassessment-20261107.json','displays/price-reconciliation.csv']:
 assert (R/file).read_bytes()==subprocess.check_output(['git','show',base+':'+file],cwd=R),file
if errors:
 print(json.dumps({'status':'FAIL','errorCount':len(errors),'errors':errors[:100]},ensure_ascii=False))
 raise SystemExit(1)
print(json.dumps({'status':'PASS','sections':results,'sectionRoutes':len(results),'canonicalAssets':141,'productProfiles':141,'productDisplays':141,'briefs':141,'factsheets':141,'contentComparisons':checks,'pricesUnchanged':True,'interviewsPublished':6,'registeredAcquisitionInterviewsPublished':6,'editorialOnlyInterviewsPublished':0,'interviewsNotPublished':135},ensure_ascii=False))
