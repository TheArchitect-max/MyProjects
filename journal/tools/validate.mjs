// Public structural and publication-boundary validator; internal editorial authorization and evidence must be verified separately before release.
import fs from 'node:fs';
import path from 'node:path';
function validateJournal(data){
 const failures=[], check=(ok,name)=>{if(!ok)failures.push(name);};
 const {registry,index,rss,sitemap,files,today}=data;
 const root="https://thearchitect-max.github.io/MyProjects/";
 const issues=registry.issues, cats=registry.categories;
 const ids=new Set(),urls=new Set(),dates=new Set();
 const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,"\\$&");
 const count=(s,p)=>[...s.matchAll(new RegExp(esc(p),"g"))].length;
 const link=(url)=>url.slice((root+"journal/").length);
 check(registry.timezone==="Europe/Amsterdam","timezone");
 check(Array.isArray(cats)&&cats.length===7&&new Set(cats.map(c=>c.id)).size===7,"seven unique disciplines");
 check(cats.every(c=>!Object.hasOwn(c,"day")),"categories independent of weekday");
 check(!/(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday) · Editorial rhythm/.test(index),"no fixed weekday category labels");
 const weekday=date=>new Intl.DateTimeFormat("en-GB",{weekday:"long",timeZone:"Europe/Amsterdam"}).format(new Date(date+"T12:00:00Z"));
 for(const match of index.matchAll(/<time datetime="(\d{4}-\d{2}-\d{2})">([^<]+)<\/time>/g)){const [,date,label]=match;check(!Number.isNaN(Date.parse(date))&&label.startsWith(weekday(date)+", "),"landing weekday matches "+date);}
 check(issues.every(i=>["approval_ref","release_record","revision","revised","gates","technical_verification"].every(k=>!Object.hasOwn(i,k))),"public registry contains no internal metadata");
 check(count(index,`<p>${issues.length} published issue${issues.length===1?"":"s"}.</p>`)===1,"archive count");
 check(count(rss,"<item>")===issues.length,"RSS count");
 check(count(index,'<script src="/MyProjects/assets/audio-player.js?v=article1" defer></script>')===1,"landing shared audio player");
 check(count(index,"id=\"latest\"")===1&&count(index,"id=\"archive\"")===1,"landing sections");
 const guids=[...rss.matchAll(/<guid[^>]*>([^<]+)<\/guid>/g)].map(x=>x[1]);
 check(guids.length===issues.length&&new Set(guids).size===issues.length,"unique RSS GUIDs");
 const sorted=[...issues].sort((a,b)=>b.published.localeCompare(a.published));
 check(sorted.every((i,n)=>guids[n]===i.url),"RSS newest first");
 for(const i of issues){
  const n=i.id, tag=s=>`${n}: ${s}`;
  check(/^TA-J-\d{4,}$/.test(n)&&!ids.has(n),tag("unique ID"));ids.add(n);
  check(/^\d{4}-\d{2}-\d{2}$/.test(i.published)&&!Number.isNaN(Date.parse(i.published))&&new Date(i.published).toISOString().slice(0,10)===i.published&&i.published<=today&&!dates.has(i.published),tag("valid unique release date"));dates.add(i.published);
  check(cats.some(c=>c.id===i.category),tag("category"));
  check(/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(i.slug)&&i.url===`${root}journal/articles/${i.published.replaceAll("-","/")}/${i.slug}/`&&!urls.has(i.url),tag("canonical URL"));urls.add(i.url);
  const p=i.url.slice(root.length)+"index.html",h=files[p]||"";
  check(count(h,`rel="canonical" href="${i.url}"`)===1&&count(h,"<h1>")===1&&count(h,"<main ")===1,tag("page and canonical"));
  check(h.includes(i.id)&&h.includes(i.title)&&h.includes(i.author)&&h.includes(i.disclosure)&&h.includes(`datetime="${i.published}"`),tag("article metadata"));
  const audioLoader='<script src="/MyProjects/assets/audio-player.js?v=article1" defer></script>';
  check(count(h,audioLoader)===1&&!/<(?:script|form|iframe)\b/i.test(h.replace(audioLoader,'')),tag("static article with shared audio player only"));
  check(count(index,`href="${link(i.url)}"`)>=2,tag("category/archive links"));
  const cat=index.split(`id="${i.category}"`)[1]?.split("</section>")[0]||"";
  check(cat.includes(`href="${link(i.url)}"`),tag("category placement"));
  const archive=index.split('id="archive"')[1]?.split("</section>")[0]||"";
  check(archive.includes(`href="${link(i.url)}"`),tag("archive placement"));
  check(count(rss,`<guid isPermaLink="true">${i.url}</guid>`)===1&&count(sitemap,`<loc>${i.url}</loc>`)===1,tag("RSS/sitemap parity"));
  check(Array.isArray(i.sources)&&i.sources.every(s=>typeof s.title==="string"&&/^https?:\/\//.test(s.url)&&/^\d{4}-\d{2}-\d{2}$/.test(s.accessed)),tag("source metadata"));
  if(i.artwork){check(i.artwork.path.startsWith("journal/assets/art/")&&Boolean(files[i.artwork.path])&&Boolean(i.artwork.alt)&&h.includes(`alt="${i.artwork.alt}"`)&&Boolean(i.artwork.rights)&&Boolean(i.artwork.credit),tag("artwork metadata and file"));}
  check(!/<aside\b[^>]*aria-label=["']Editorial note["']/i.test(h)&&!/<p[^>]*>\s*Revision R\d+\b/i.test(h)&&!/<p class="article-byline">[^\n]*\(R\d+\)/i.test(h),tag("no internal editorial notes or revision identifiers"));
  check(Boolean(i.disclosure)&&typeof i.disclosure==="string",tag("reader-facing attribution"));
 }
 if(issues.length){const latest=index.split('id="latest"')[1]?.split("</section>")[0]||"";check(latest.includes(`href="${link(sorted[0].url)}"`),"latest placement");}
 check([...index.matchAll(/href="#([^"]+)"/g)].every(m=>index.includes(`id="${m[1]}"`)),"landing fragment targets");
 return failures;
}
const root=process.cwd();
const read=p=>{const abs=path.resolve(root,p);if(!abs.startsWith(root+path.sep))throw Error('Unsafe path '+p);return fs.readFileSync(abs,'utf8');};
const registry=JSON.parse(read('journal/data/issues.json'));
const files={};
for(const i of registry.issues){for(const p of [i.url.replace('https://thearchitect-max.github.io/MyProjects/','')+'index.html',i.artwork?.path].filter(Boolean)){try{files[p]=read(p);}catch{}}}
const today=new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Amsterdam',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
const failures=validateJournal({registry,index:read('journal/index.html'),rss:read('journal/rss.xml'),sitemap:read('sitemap.xml'),files,today});
if(failures.length){console.error(failures.join('\n'));process.exitCode=1;}else{console.log('PASS: structural journal checks; '+registry.issues.length+' issue(s)');}
