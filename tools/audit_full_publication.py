#!/usr/bin/env python3
"""Current static publication audit: test every canonical product and local target."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit,unquote
from collections import Counter
import json,csv,re,subprocess,sys,ast,hashlib
from xml.etree import ElementTree as ET
from pypdf import PdfReader
R=Path(__file__).resolve().parents[1]
BASE='https://thearchitect-max.github.io/MyProjects/'
def read(p):return json.loads((R/p).read_text())
def require(x,msg):
 if not x:raise ValueError(msg)
class Page(HTMLParser):
 def __init__(self,text):
  super().__init__(convert_charrefs=True);self.ids=[];self.links=[];self.meta={};self.canon=[];self.images=[];self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if tag=='link' and a.get('rel')=='canonical':self.canon.append(a.get('href'))
  if tag=='meta' and a.get('name'):self.meta[a['name']]=a.get('content')
  if tag=='img':self.images.append(a)
  for k in ('href','src','poster'):
   if a.get(k):self.links.append((tag,k,a[k]))
def canonical_path(url):
 u=urlsplit(url)
 if u.netloc.lower()!='thearchitect-max.github.io':return None
 require(u.path.startswith('/MyProjects/'),'outside publication: '+url)
 rel=unquote(u.path[len('/MyProjects/'):])
 require('..' not in Path(rel).parts,'traversal: '+url)
 p=R/rel
 if p.is_dir() or u.path.endswith('/'):p=p/'index.html'
 return p.relative_to(R).as_posix()
def main(rendered=None,diagnostic=False):
 c=read('assets/buyer-catalogue.json')['projects'];prices=read('assets/pricing-catalogue.json');d={x['ref']:x for x in read('assets/buyer-dossiers.json')['projects']}
 require(len(c)==len(d)==141,'project count')
 byp={x['ref']:x for x in prices['projects']}
 # Parse all tracked public files, including historical aliases. Ignore generated caches.
 tracked=subprocess.check_output(['git','ls-files','-z'],cwd=R).decode().split('\0')
 paths=[R/p for p in tracked if p and (R/p).is_file()]
 htmls={p.relative_to(R).as_posix():Page(p.read_text()) for p in paths if p.suffix=='.html'}
 dynamic={key for key,p in htmls.items() if any('assets/im.js?' in url for _,_,url in p.links)}
 if rendered:
  rd=Path(rendered)
  for key in dynamic:
   p=rd/key
   # Only the standard 161 generated buyer routes are rendered by the VM harness.
   if p.is_file():htmls[key]=Page(p.read_text())
  require(sum((rd/key).is_file() for key in dynamic)>=161,'incomplete rendered page set')
 alias_frag={'valuation-review':'pricing','assessment-criteria':'qualification','calculation-check':'calculation','cost-basis':'pricing-sources','product-scope':'overview'}
 errors=[];nlinks=fragments=0;skips=0
 for key,p in htmls.items():
  duplicate=[x for x,n in Counter(p.ids).items() if n>1]
  if duplicate:errors.append(('duplicate IDs',key,duplicate))
  # Canonical URL must be an existing path (redirects may have a different canonical target).
  for url in p.canon:
   if not url or canonical_path(url) not in htmls:errors.append(('canonical',key,url))
  for tag,k,link in p.links:
   if link.startswith(('data:','mailto:','tel:','blob:','javascript:')):continue
   url=urljoin(BASE+key,link);target=canonical_path(url)
   if target is None:continue
   nlinks+=1
   if not (R/target).is_file():errors.append(('missing path',key,link));continue
   frag=unquote(urlsplit(url).fragment)
   if not frag or target not in htmls:continue
   dest=htmls[target]
   if target in dynamic and (not rendered or not (Path(rendered)/target).is_file()):skips+=1;continue
   if frag not in dest.ids and not (target in dynamic and alias_frag.get(frag) in dest.ids):errors.append(('missing fragment',key,link))
   else:fragments+=1
 for p in paths:
  if p.suffix=='.json':
   def unique(pairs):
    out={}
    for k,v in pairs:
     require(k not in out,'duplicate JSON key '+str(p)+': '+k);out[k]=v
    return out
   json.loads(p.read_text(),object_pairs_hook=unique)
  elif p.suffix=='.py':ast.parse(p.read_text(),filename=str(p))
  elif p.suffix in ('.js','.cjs'):subprocess.run(['node','--check',str(p)],check=True,stdout=subprocess.DEVNULL)
  elif p.suffix=='.xml':ET.parse(p)
 with (R/'displays/catalogue.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
 require(len(rows)==141 and len({x['Reference'] for x in rows})==141,'catalogue CSV identity count')
 csvby={x['Reference']:x for x in rows};pdfs=pdfpages=fields=0
 for a in c:
  ref=a['ref'];folder=R/'displays/products'/a['slug'];p=byp[ref];v=d[ref];page=htmls[(folder/'index.html').relative_to(R).as_posix()]
  require(page.meta.get('asset-reference')==ref and page.meta.get('asset-alias')==a['referenceName'],'identity '+ref)
  require(page.canon==[a['displayUrl']],'display canonical '+ref)
  brief=(folder/'product-brief.md').read_text();pdf=PdfReader(folder/'factsheet.pdf',strict=True)
  require(len(pdf.pages)==4,'PDF pages '+ref)
  pdfs+=1;pdfpages+=len(pdf.pages);pdftext=' '.join((p.extract_text() or '') for p in pdf.pages)
  require(ref in pdftext and a['referenceName'] in pdftext,'PDF identity '+ref)
  require(ref in brief and v['version'] in brief,'brief edition '+ref)
  for field in prices['fields']:
   key=field['key'];val=p['values'][key];usd=p['valuesUSD'][key.replace('EUR','USD')]
   require(int(csvby[ref][key])==val and int(csvby[ref][key.replace('EUR','USD')])==usd,'CSV price '+ref+' '+key)
   require(format(val,',') in pdftext and format(usd,',') in pdftext and format(val,',') in brief and format(usd,',') in brief,'download price '+ref+' '+key);fields+=2
  require(csvby[ref]['Product_edition']==v['version'] and csvby[ref]['Development_edition']==v['developmentEdition'],'CSV edition '+ref)
 for name in ['buyer-catalogue.json','buyer-dossiers.json','pricing-catalogue.json','calculation-validation.json','evaluation-sources.json','pricing-math.js']:
  require((R/'assets'/name).read_bytes()==(R/'displays/assets'/name).read_bytes(),'mirror data mismatch '+name)
 # URLs in sitemap must be unique, valid and cover all canonical buyer routes.
 locs=[e.text for e in ET.parse(R/'sitemap.xml').iterfind('.//{*}loc')]
 require(len(locs)==len(set(locs)),'duplicate sitemap locations')
 for url in locs:require(canonical_path(url) in htmls,'sitemap target '+url)
 require(BASE+'displays/' in locs and BASE+'strategy.html' in locs and BASE+'source-review-20261210.html' in locs,'missing primary sitemap destinations')
 stats=dict(status='FAIL' if errors else 'PASS',trackedFiles=len(paths),htmlPages=len(htmls),dynamicRoutes=len(dynamic),localLinks=nlinks,verifiedFragments=fragments,unrenderedFragmentTargets=skips,canonicalProductPDFs=pdfs,pdfPages=pdfpages,EURandUSDValuesPerFormat=fields,sitemapURLs=len(locs),errors=len(errors))
 print(json.dumps(stats))
 if errors:
  # Aggregate all failures, rather than silently accepting a partial link audit.
  for error,n in Counter((a,b,c if isinstance(c,str) else str(c)) for a,b,c in errors).items():print(json.dumps([*error,n]))
  if not diagnostic:raise SystemExit(1)
 return stats
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 and sys.argv[1]!='--diagnostic' else None,'--diagnostic' in sys.argv)
