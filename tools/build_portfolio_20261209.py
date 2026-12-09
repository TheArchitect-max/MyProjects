#!/usr/bin/env python3
"""Regenerate the public static site from the frozen November price baseline."""
# Historical financial reproduction: never overwrite the current reviewed publication.
from pathlib import Path as _GuardPath
import json as _guard_json
_guard_root=_GuardPath(__file__).resolve().parents[1]
if (_guard_root/'audits/PORTFOLIO_MAIN_STATUS_20261210.json').exists():
 raise SystemExit('Historical generation blocked on the current publication. Use a detached checkout of the original dated snapshot.')

import json,re,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def run(*a):subprocess.run(a,cwd=R,check=True)
def read(p):return json.loads((R/p).read_text())
def change(p,fn):
 f=R/p;s=f.read_text();f.write_text(fn(s))
run(sys.executable,'tools/prepare_portfolio_20261209.py')
a=read('audits/PORTFOLIO_SOURCE_PRICE_REFRESH_20261209.json')
n=a['inventory']['privateRepositories'];total=a['currentAskingEUR'];cost=a['currentRecreationEUR'];offer=a['offer']['packageAskingEUR'];saving=total-offer
assert (n,total,cost,offer)==(141,26202500,109954500,23582250),(n,total,cost,offer)
def counts(s):return re.sub(r'(?<![\d-])127(?!\d)',str(n),s)
def current(s):
 return counts(s).replace('29 November 2026','9 December 2026').replace('29 NOVEMBER 2026','9 DECEMBER 2026').replace('November 29, 2026','December 9, 2026').replace('six portfolio','twenty portfolio').replace('Six portfolio','Twenty portfolio').replace('121 + 6','121 + 20').replace('121 PASS / 6 provisional','121 PASS / 20 provisional').replace('TA-IP-122 through TA-IP-127','TA-IP-122–127 and TA-IP-129–142').replace('57 / 54 / 16','60 / 58 / 23').replace('<strong>57</strong>labelled developed software','<strong>60</strong>labelled developed software').replace('<strong>54</strong>labelled prototypes','<strong>58</strong>labelled prototypes').replace('<strong>16</strong>labelled research software','<strong>23</strong>labelled research software')
bridge=f"127 retained projects and 14 newly included private projects: EUR {a['baselineAskingEUR']:,} plus EUR {a['existingAskingIncrementEUR']:,} for distinct additional work and EUR {a['newProjectAskingEUR']:,} for new standalone scopes. Current combined seller asking references: EUR {total:,}."
oldbridge='127 retained projects: the EUR 25,866,000 seller reference total dated 19 November is reduced by the EUR 21,500 retired asset and increased by EUR 114,500 for newly identified scope. Current combined seller asking references: EUR 25,959,000.'
def sync(s):
 s=s.replace('PORTFOLIO_SOURCE_PRICE_REFRESH_20261129.json','PORTFOLIO_SOURCE_PRICE_REFRESH_20261209.json').replace("refresh_refs={x['ref'] for x in refresh['changedProjects']}","refresh_refs={x['ref'] for x in c['projects']}")
 s=s.replace(oldbridge,bridge).replace('The retained 19 November individual seller baselines','The retained 29 November individual seller baselines')
 target=" s=re.sub(r'(<div><span>Seller asking reference</span><strong>)EUR [\\d,]+',lambda m:m[1]+money(values['sellerAskEUR']),s)"
 if 'scope-columns">.*?</div></div>' not in s:
  assert target in s
  s=s.replace(target,target+"\n s=re.sub(r'<div class=\"scope-columns\">.*?</div></div>',lambda _: '<div class=\"scope-columns\"><div><h3>Offered first-party scope</h3>'+ul(a['offeredScope'])+'</div><div><h3>Separately scoped or excluded</h3>'+ul(a['excludedScope'])+'</div></div>',s,count=1,flags=re.S)")
 return s
change('tools/sync_project_publications.py',sync)
change('tools/build_project_factsheets.py',lambda s:re.sub(r"refresh_refs=\{x\['ref'\] for x in json.loads\([^\n]+", "refresh_refs={x['ref'] for x in json.loads((R/'assets/buyer-catalogue.json').read_text())['projects']}",s).replace('Main and every open source head reconciled with retained project-specific implementation inspection','Current main identity and available candidate references reconciled with documentary project scope'))
change('tools/build_pages.py',lambda s:counts(s).replace('showroom46-source-refresh-20261129','showroom47-source-refresh-20261209'))
def thesis(s):
 s=current(s)
 s=s.replace('Public publication infrastructure and seller-excluded archives receive no standalone asset identity or price.','Only the two public publication repositories are excluded. Private supporting work is priced separately without duplicating underlying assets.')
 return s.replace('Two public publication repositories, a private supporting dossier and four other repositories outside this existing catalogue update are excluded from the offering.','Only the two public publication repositories are excluded; the private supporting projects include unique work only.')
change('portfolio-thesis.md',thesis)
def js(s):
 s=current(s)
 s=re.sub(r'numbered consecutively from .*? through .*?\.', 'identified by fixed references; retired TA-IP-128 is not reused.',s)
 s=s.replace('The catalogue and acquisition-publication repositories are presentation infrastructure, not additional offered assets.','Only the two public presentation repositories are excluded; private supporting projects are priced for unique work only.')
 s=s.replace('<strong>134</strong><small>Dated inventory','<strong>143</strong><small>Dated inventory').replace('<strong>3</strong><small>Publication and acquisition documentation','<strong>2</strong><small>Public publication repositories')
 return re.sub(r'<p class="fine">The November 29 inventory[^<]*</p>','<p class="fine">143 accessible repositories: 141 private assets and two public publication repositories. Retired TA-IP-128 is not reused.</p>',s)
change('assets/im.js',js)
change('README.md',lambda s:current(s).replace(oldbridge,bridge))
run(sys.executable,'tools/sync_project_publications.py')
for path in ['portfolio-register.html','portfolio-evaluation.html','portfolio-pricing-review.html','displays/index.html']:
 def fix(s):
  s=current(s).replace('Both public publication repositories and the private confidential supporting dossier are outside the saleable project count; the earlier excluded literary archive is absent from the 29 November inventory.','Only the two public publication repositories are excluded. Private supporting projects include unique work only.')
  s=s.replace('141 retained projects and 14 newly included','127 retained projects and 14 newly included')
  return s.replace('All 141 private project sources have received an individual source-documentation desk review on the recorded source state.','All 127 previously listed main heads were compared; 14 newly included private projects received a source-documentation scope review. Prior documentary evidence was retained where unchanged.')
 change(path,fix)
run(sys.executable,'tools/build_project_factsheets.py')
run(sys.executable,'tools/build_pages.py')
run('node','tools/build_calculation_check.cjs')
for p in ['tools/validate_pricing_math.cjs','tools/validate_display_publication_math.cjs','tools/validate_publication.py','tools/validate_disclosure.py']:
 change(p,lambda s:counts(s).replace('508','564').replace('1016','1128').replace('25959000',str(total)).replace('381','423'))
usd=(offer*10968+5000)//10000
def full(s):
 for x,y in [('25959000',str(total)),('2595900',str(saving)),('23363100',str(offer)),('25624648',str(usd)),('25,624,648',f'{usd:,}'),('2,595,900',f'{saving:,}'),('23,363,100',f'{offer:,}'),('126,873','140,859'),('1,522,476','1,690,308')]:s=s.replace(x,y)
 return counts(s)
change('tools/validate_full_portfolio_offer.cjs',full)
def showroom(s):
 s=counts(s).replace('254','282').replace('numbered consecutively from TA-IP-001 through TA-IP-127.','retired TA-IP-128 is not reused.')
 s=re.sub(r' assert.equal\(JSON.stringify\(scopes.map\(s=>\[s.count,s.ask,s.recreation\]\)\),JSON.stringify\(\[\[14,3465000,12358000\].*?\)\);',f' assert.equal(scopes[0].count,14);assert.equal(scopes[1].count,26);assert.deepEqual([scopes[2].count,scopes[2].ask,scopes[2].recreation],[141,{offer},{cost}]);',s)
 s=s.replace('25959000',str(total)).replace('assert.equal(defaultCase.cost,866250);','assert.equal(defaultCase.cost,scopes[0].ask*0.25);').replace('assert(Math.abs(defaultCase.breakeven-1292079.4)<2);','assert(Math.abs(defaultCase.breakeven-(scopes[0].ask+defaultCase.cost)/[1,2,3,4,5].reduce((v,i)=>v+1/Math.pow(1.15,i),0))<2);').replace('assert(Math.abs(defaultCase.capacity-15894525.49)<2);','assert(Math.abs(defaultCase.capacity-(5000000*[1,2,3,4,5].reduce((v,i)=>v+1/Math.pow(1.15,i),0)-defaultCase.cost))<2);').replace('assert(Math.abs(defaultCase.avoidedPercent-35.05)<0.01);','assert(Math.abs(defaultCase.avoidedPercent-((scopes[0].ask+defaultCase.cost)/scopes[0].recreation)*100)<0.01);').replace('5840775',str(offer/4))
 return s
change('tools/validate_buyer_showroom.cjs',showroom)
print('Static generation complete; validation required before publication.')
