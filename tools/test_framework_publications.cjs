#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const root=path.resolve(__dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const page=read('governance-framework.html'),home=read('index.html'),main=read('assets/im.js'),gen=read('tools/build_pages.py'),map=read('sitemap.xml'),enterprise=read('enterprise-framework.html'),readme=read('README.md');
let count=0;
function check(name,condition){assert.ok(condition,name);count++;console.log('PASS '+name);}
new vm.Script(main);check('script syntax',true);
const obsolete=/draft2digital|4546957|e[- ]?book|Professional Reference Edition|Rayford Aquirre|reference-cover\.svg|professional-cover\.svg|THE_ARCHITECT_V1\.0_PUBLIC_PREVIEW|framework-publications\.js|data-framework-sale|\$39\.99|\$14\.50|\$99\.00/i;
for(const [name,source] of Object.entries({page,home,main,gen,enterprise,readme}))check('current presentation only: '+name,!obsolete.test(source));
check('single commercial offer',page.includes('Separate product section')&&page.includes('Commercial Enterprise Edition V1.1 CE6'));
check('public boundary',page.includes('not independent reviews')&&page.includes('Private Master Edition is not offered')&&!page.includes('.zip"'));
for(const [name,source] of Object.entries({enterprise}))check('enterprise scope: '+name,source.includes('https://payhip.com/b/S8cYg')&&source.includes('CE6-L1')&&source.includes('€14,400')&&source.includes('€10,800')&&source.includes('27 assurance controls')&&source.includes('39 governance templates'));
for(const [name,source] of Object.entries({page,enterprise,main}))check('no obsolete CE2 commercial terms: '+name,!/V1\.1 CE2|CE2-L1|\$10,000|19 assurance controls|25 governance templates/.test(source));
check('homepage and navigation',main.includes("['enterprise-framework.html','THE ARCHITECT — Enterprise Edition']")&&main.includes('enterprise-framework.html#licence')&&home.includes('enterprise-framework.html'));
for(const [name,source] of Object.entries({page,home,main}))check('no commercial product details outside dedicated section: '+name,!/payhip-embed-page|payhip\.com\/b\/S8cYg|€10,800|€14,400|embed-page\.js/.test(source));
check('dedicated Payhip embed',enterprise.includes('class="payhip-embed-page" data-key="S8cYg"')&&enterprise.split('https://payhip.com/embed-page.js?v=24u68985').length===2);
check('generator and sitemap',gen.includes("BASE+'enterprise-framework.html'")&&map.split('<loc>https://thearchitect-max.github.io/MyProjects/enterprise-framework.html</loc>').length===2&&map.split('<loc>https://thearchitect-max.github.io/MyProjects/governance-framework.html</loc>').length===2);
for(const p of ['assets/publications/reference-cover.svg','assets/publications/professional-cover.svg','assets/publications/THE_ARCHITECT_V1.0_PUBLIC_PREVIEW_WEB.pdf','assets/framework-publications.js'])check('retired public artifact absent: '+p,!fs.existsSync(path.join(root,p)));
console.log(count+' publication checks passed');
