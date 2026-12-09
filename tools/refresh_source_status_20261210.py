#!/usr/bin/env python3
"""Dated source-status refresh: preserve the entire accepted price ledger."""
from pathlib import Path
import json,re,subprocess,sys
from html import escape as E
from xml.etree import ElementTree as ET
R=Path(__file__).resolve().parents[1]
BASE='https://thearchitect-max.github.io/MyProjects/'
DATE='2026-12-10'
def read(p):return json.loads((R/p).read_text())
def write(p,v):(R/p).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def run(*a):subprocess.run(a,cwd=R,check=True)
q=read('assets/portfolio-reassessment-20261107.json')
d=read('assets/buyer-dossiers.json')
c=read('assets/buyer-catalogue.json')
assert len(q['assessments'])==len(d['projects'])==len(c['projects'])==141
identity=read('audits/ASSET_IDENTITY_VERIFICATION_20261209.json')
registered={x['ref']:x['identityCommit'] for x in identity['newRegistrations']}
assert len(registered)==20
updates={
'TA-IP-094':{
'sha':'0cb970d05815ce01aff8c38cda6981278b6be46a','status':'DOCUMENTATION_ONLY',
'label':'Documentation advanced; R22 product runtime unchanged. Separate V17 R81A research diagnostic is source-reported as accepted within scope; source, training and promotion remain on hold.',
'evidence':'R22 remains the accepted learner-facing baseline. The new documentation records the separate V17 R81A diagnostic as scoped acceptance, without a new runtime or transcription release.',
'limits':'V13 remains active; V16 terminal failure is retained. V17 training and promotion, microphone practice, independent learner and device outcomes and commercial service remain unaccepted.',
'development':'R22 runtime unchanged; separately scoped V17 R81A diagnostic and documented next-stage plan. No newly accepted transcription model.'},
'TA-IP-110':{
'sha':'cb73c5846adedd3fc2d1f081db8c3694720b8373','status':'SOURCE_REPORTED_BOUNDED_ACCEPTANCE',
'label':'W2C7-R offline metadata transport and recovery-integrity scope accepted in source records. No live publisher acquisition or independent scientific qualification.',
'evidence':'Source records report W2C7-R offline transport acceptance and recovery integrity, with repeated CPU regression and matching synthetic replays. No actual publisher requests were made in this transport stage.',
'limits':'Official comparison, exposure, full semantic review and scientific qualification remain on hold. Exact legacy file hashes and licences remain unresolved; no physical hypothesis is independently established.',
'development':'W2C7-R bounded offline engineering acceptance reported; the next controlled live acquisition requires separate authorization.'},
'TA-IP-135':{
'sha':'bae0cdfa8acf80fa809e6648ad581e68d3b093ea','status':'SOURCE_REPORTED_PRIVATE_HANDOFF',
'label':'RC5 P10 WP1–WP5 private engineering acceptance and reproducible offline handoff reported. No external release, production deployment or security certification.',
'evidence':'Source records report RC5 private T1 engineering acceptance through P10 WP5, integrated evidence presentation and reproducible offline handoff. Native regression and CLI qualification remain source-reported.',
'limits':'Private offline engineering only; no external security certification, live scanning, vulnerability exploitability assessment or deployed service.',
'development':'RC5 P10 private engineering and handoff accepted in source records; broader release and independent acceptance remain open.'}}
byd={a['ref']:a for a in d['projects']}
for a in q['assessments']:
 ref=a['id'];u=updates.get(ref)
 if u:
  status=u['status'];observed=u['sha'];label=u['label']
  a['checkedOn']=DATE
  a['developmentEvidence']=u['evidence']
  a['currentLimitations']=u['limits']
  a['currentCandidateSummary']=u['development']
  a['demonstratedScope']=a['demonstratedScope'].replace('Main has not advanced.','Runtime was unchanged at the dated offered scope.')
  v=byd[ref]
  v['offeredEdition']=v['offeredEdition'].replace('Main has not advanced.','Runtime was unchanged at the dated offered scope.')
  v['developmentEdition']=u['development']
  v['productDetails']=[x for x in v['productDetails'] if x['title']!='Latest source review — 10 December 2026']+[{'title':'Latest source review — 10 December 2026','text':u['label'],'items':[u['limits'],'Dated offered scope and seller price remain unchanged; any expanded transfer scope requires separate agreement.']}]
 elif ref in registered:
  status='IDENTITY_ONLY';observed=registered[ref];label='Only the previously verified administrative identity-registration commit differs from the dated technical baseline. No new product scope established.'
 else:
  status='UNCHANGED_MAIN';observed=a.get('sourceMainSha') or a.get('sourceMainCommitSha');label='Current main head matches the recorded technical source baseline. No new main-branch product scope established.'
 assert isinstance(observed,str) and re.fullmatch('[a-f0-9]{40}',observed),ref
 a.update(latestMainReviewDate=DATE,latestMainReviewStatus=status,latestMainReviewLabel=label,latestMainObservedSha=observed)
write('assets/portfolio-reassessment-20261107.json',q)
write('assets/buyer-dossiers.json',d)
run(sys.executable,'tools/sync_project_publications.py','--source-status-only')
run(sys.executable,'tools/build_project_factsheets.py','--source-status-only')
byq={a['id']:a for a in q['assessments']}
records=[]
for a in c['projects']:
 ref=a['ref'];x=byq[ref];label=x['latestMainReviewLabel']
 records.append({'ref':ref,'title':a['title'],'status':x['latestMainReviewStatus'],'summary':label,'displayUrl':a['displayUrl'],'profileUrl':a['profileUrl']})
 path=R/'displays/products'/a['slug']/'index.html';s=path.read_text()
 s=re.sub(r'<section class="section" data-main-review-20261210="[^"]+">.*?</section>','',s,flags=re.S)
 assert s.count('</main>')==1,ref
 block='<section class="section" data-main-review-20261210="'+ref+'"><div class="shell"><h2>Latest main-branch review · 10 December 2026</h2><p>'+E(label)+'</p><p>Dated offered edition and asking reference are unchanged. No fresh private product execution or independent acceptance. <a href="'+BASE+'source-review-20261210.html#'+ref+'">Project source review register</a> · <a href="'+BASE+'strategy.html">Development &amp; investment strategy</a></p></div></section>'
 path.write_text(s.replace('</main>',block+'</main>'))
# Keep the existing evaluation table in sync without rewriting its historical price commentary.
path=R/'portfolio-evaluation.html';s=path.read_text()
for ref,u in updates.items():
 a=byq[ref];old=re.search(r'<tr\b[^>]*>\s*<td>'+ref+r'</td>.*?</tr>',s,re.S);assert old,ref
 row=old.group(0);assert '</td></tr>' in row
 new=row.replace('</td></tr>','<p><strong>10 December source update:</strong> '+E(u['label'])+'</p></td></tr>')
 # Idempotence if regenerated from the same input.
 if '10 December source update:' not in row:s=s[:old.start()]+new+s[old.end():]
path.write_text(s)
from collections import Counter
counts=Counter(a['status'] for a in records)
assert counts['UNCHANGED_MAIN']==119 and counts['IDENTITY_ONLY']==19 and sum(counts.values())==141 and sum(counts[k] for k in ['DOCUMENTATION_ONLY','SOURCE_REPORTED_BOUNDED_ACCEPTANCE','SOURCE_REPORTED_PRIVATE_HANDOFF'])==3
audit={'schema':'public-source-head-review-1','reviewedOn':DATE,'inventory':{'repositories':143,'privateAssets':141,'publicationRepositories':2,'unlistedPrivateAssets':0,'missingAssets':0},'comparison':dict(counts),'scope':'All accessible private default-branch heads compared to dated source technical anchors. Three changed non-administrative scopes reviewed using source records. Open candidates were not exhaustively re-reviewed. No fresh private product test execution, price increase, rights, security or market acceptance.','projects':records}
write('audits/PORTFOLIO_MAIN_STATUS_20261210.json',audit)
rows=''.join('<tr id="'+x['ref']+'"><th scope="row">'+x['ref']+'</th><td><a href="'+E(x['displayUrl'],quote=True)+'">'+E(x['title'])+'</a></td><td>'+E(x['status'].replace('_',' ').title())+'</td><td>'+E(x['summary'])+'</td></tr>' for x in records)
page='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="dark"><title>Project source status — 10 December 2026</title><link rel="canonical" href="'+BASE+'source-review-20261210.html"><link rel="stylesheet" href="/MyProjects/assets/im4.css?v=im36"><link rel="stylesheet" href="/MyProjects/assets/buyer-showroom.css?v=seller17-completion-20261121"></head><body><main id="main"><section class="page-hero"><div class="shell"><p class="eyebrow">Portfolio source review · 10 December 2026</p><h1>All 141 project source identities reconciled.</h1><p class="lede">119 unchanged main heads, 19 identity-only changes, three documentary or engineering scope updates. No new asking prices or independently executed private-product tests.</p><p>Open candidates have not been exhaustively re-reviewed. This register records the current default-branch comparison, not a new release or legal, market or security certification.</p><div class="actions"><a class="btn primary" href="/MyProjects/displays/">Project displays</a><a class="btn" href="/MyProjects/strategy.html">Development &amp; investment strategy</a><a class="btn" href="/MyProjects/">Return to overview</a></div></div></section><section class="section"><div class="shell"><div class="price-table-wrap" style="overflow:auto"><table class="price-table"><thead><tr><th>Reference</th><th>Project</th><th>Source observation</th><th>Scope and limitations</th></tr></thead><tbody>'+rows+'</tbody></table></div></div></section></main><footer class="footer"><div class="shell">© 2026 THEARCHITECT_MAX · Public buyer information only.</div></footer></body></html>\n'
(R/'source-review-20261210.html').write_text(page)
p=R/'sitemap.xml';s=p.read_text();link=BASE+'source-review-20261210.html'
if link not in s:p.write_text(s.replace('</urlset>','<url><loc>'+link+'</loc></url></urlset>'))
print('141 default-branch observations; 3 updated product dossiers and factsheets; all price data unchanged.')
