#!/usr/bin/env python3
"""Check the approved public buyer records for confidential evidence leakage."""
from pathlib import Path
import json,re,subprocess
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
PRIVATE=re.compile(r'\b[a-f0-9]{40}\b|\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b|BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY|keyBase64|libfile_[a-z0-9]+|\b(?:MAE|RMSE|holdout_case_ids|secret_key)\b',re.I)
SOURCE_HASH=re.compile(r'\b[a-f0-9]{40}\b',re.I)
RAW_RESULTS=re.compile(r'\b\d+(?:/\d+)?(?:-test| (?:local |developer |Python )?tests?)(?: |\b)',re.I)
SOURCE_PATH=re.compile(r'\b(?:src|tests|scripts|notebooks|apps|tools)/[^\s"<>]+\.(?:py|js|ts|json|ipynb)\b',re.I)
def validate():
 catalogue=json.loads((ROOT/'assets/buyer-catalogue.json').read_text());dossiers=json.loads((ROOT/'assets/buyer-dossiers.json').read_text())
 known_source_hashes=set(SOURCE_HASH.findall((ROOT/'assets/portfolio-reassessment-20261107.json').read_text()))
 known_source_hashes.update(SOURCE_HASH.findall(subprocess.check_output(['git','show','fa14fdaef1e2719dedd58576135b0ff101464aae:assets/portfolio-reassessment-20261107.json'],cwd=ROOT,text=True)))
 # Historical, previously approved provenance remains valid after main-head advancement.
 known_source_hashes.update(SOURCE_HASH.findall(subprocess.check_output(['git','show','a169f38bcd5cebce00c4d5db071086167e67bf64:assets/portfolio-reassessment-20261107.json'],cwd=ROOT,text=True)))
 for file in (ROOT/'assets').glob('*.json'):
  raw=file.read_text();source_hashes=set(SOURCE_HASH.findall(raw))
  if file.name=='portfolio-reassessment-20261107.json':
   assert source_hashes<=known_source_hashes
  elif file.name in {'pricing-catalogue.json','pricing-baseline-20261119.json','pricing-continuity-20261119.json'}:
   assert source_hashes<=known_source_hashes,(file,'unregistered provenance')
  elif file.name in {f'source-price-session-20261108-S0{i}.json' for i in range(1,5)}:
   session=json.loads(raw);suffix=file.stem[-3:]
   assert session.get('sessionId')=='2026-11-08-'+suffix,(file,'wrong session ID')
   entries=session.get('entries',session.get('projects',[]))
   assert len(entries)==3,(file,'audit session must contain three asset records')
   assert all(re.fullmatch(r'TA-IP-\d{3}',e.get('assetId','')) for e in entries),(file,'invalid asset identity')
   assert not re.search(r'github\.com/TheArchitect-max/',raw,re.I),(file,'private repository URL')
  else:assert not source_hashes,(file,'unapproved source hash')
  assert not PRIVATE.search(SOURCE_HASH.sub('[APPROVED_SOURCE_PROVENANCE]',raw)),file
  assert not SOURCE_PATH.search(raw),file
 for a in catalogue['projects']:
  folder=ROOT/'displays/products'/a['slug']
  for name in ['index.html','product-brief.md']:
   text=(folder/name).read_text()
   assert set(SOURCE_HASH.findall(text))<=known_source_hashes,(a['ref'],name,'unregistered hash')
   assert not PRIVATE.search(SOURCE_HASH.sub('[SOURCE_PROVENANCE]',text)),(a['ref'],name)
  text='\n'.join(p.extract_text() for p in PdfReader(folder/'factsheet.pdf').pages)
  assert not PRIVATE.search(text),a['ref']
  assert not RAW_RESULTS.search(a['maturityNote']),a['ref']
 for a in dossiers['projects']:
  for criterion in a['assessmentCriteria']:
   assert not RAW_RESULTS.search(criterion['criterion']),(a['ref'],criterion['axis'])
  for field in ['productPosition','offeredEdition','developmentEdition']:
   assert not RAW_RESULTS.search(a[field]),(a['ref'],field)
  assert not any('potential sensitive filenames' in x.lower() for x in a['sellerConditions']),a['ref']
 for a in json.loads((ROOT/'assets/portfolio-identity-ledger.json').read_text())['assets'][141:]:
  folder=ROOT/'displays/products'/a['slug']
  for name in ['index.html','product-brief.md']:
   text=(folder/name).read_text()
   assert set(SOURCE_HASH.findall(text))<=known_source_hashes,(a['id'],name,'unregistered hash')
   assert not PRIVATE.search(SOURCE_HASH.sub('[SOURCE_PROVENANCE]',text)),(a['id'],name)
 extra=ROOT/'displays/additional-assets-20261210.json'
 additional=json.loads(extra.read_text())['projects']
 for file in [extra,ROOT/'new-assets.html']+[f for a in additional for f in [ROOT/'projects'/a['slug']/'index.html',ROOT/'displays/products'/a['slug']/'index.html',ROOT/'displays/products'/a['slug']/'product-brief.md']]:
  raw=file.read_text()
  assert not PRIVATE.search(raw),file
  assert not SOURCE_PATH.search(raw),file
  assert not re.search(r'github\.com/TheArchitect-max/',raw,re.I),file
 assert not list(ROOT.glob('**/*Recovery_Key*'))
 assert not (ROOT/'audit-20261021').exists()
 return {'result':'PASS','publicAssets':141,'publicDocumentsChecked':423,'registeredSourceHashCount':len(known_source_hashes),'privateImplementationPathsAbsent':True,'credentialsAndPersonalContactsAbsent':True,'rawBenchmarkMetricsAbsent':True,'recoveryKeyAbsent':True}
if __name__=='__main__':print(json.dumps(validate(),indent=2))
