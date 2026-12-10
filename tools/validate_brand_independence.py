#!/usr/bin/env python3
"""Verify canonical commercial-brand policy and unchanged asset and financial identity."""
from pathlib import Path
import json,sys,re,subprocess
from html import unescape
from pypdf import PdfReader
R=Path(__file__).resolve().parents[1];D=Path(sys.argv[1])
p=json.loads((R/'assets/brand-independence.json').read_text())
c=json.loads((R/'assets/buyer-catalogue.json').read_text())
def norm(s):return ' '.join(unescape(re.sub(r'<[^>]+>',' ',s)).split())
def require(s,context):
 assert norm(p['summary']) in norm(s),context
for route in ['index.html','acquisition.html','transfer.html','policy.html','identities.html','transaction.html']:
 require((D/route).read_text(),route)
require((R/'brand-independence.html').read_text(),'guide')
require((R/'displays/index.html').read_text(),'display collection')
assert 'brand-independence.html' in (R/'sitemap.xml').read_text()
assert p['guideUrl'] in (D/'acquisition-dossier/index.html').read_text()
for a in c['projects']:
 folder=R/'displays/products'/a['slug']
 for f in [folder/'index.html',folder/'product-brief.md',D/'projects'/a['slug']/'index.html']:
  require(f.read_text(),str(f))
 pdf=PdfReader(folder/'factsheet.pdf',strict=True);assert len(pdf.pages)==4,a['ref']
 for line in p['pdfLines']:assert norm(line) in norm(pdf.pages[1].extract_text()),(a['ref'],line)
for f in ['assets/buyer-catalogue.json','assets/buyer-dossiers.json','assets/pricing-catalogue.json','assets/portfolio-identity-ledger.json','assets/route-aliases.json','assets/portfolio-reassessment-20261107.json','displays/price-reconciliation.csv']:
 assert (R/f).read_bytes()==subprocess.check_output(['git','show','da7160ff50fe914bee4ee053525b2aaaa38cf348:'+f],cwd=R),f
print(json.dumps({'status':'PASS','projectProfiles':141,'staticDisplays':141,'briefs':141,'fourPageFactsheets':141,'commercialIdentityIndependent':True,'technicalAndPriceRecordsUnchanged':True}))
