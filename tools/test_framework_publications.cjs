#!/usr/bin/env node
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const root=path.resolve(__dirname,'..');
const read=p=>fs.readFileSync(path.join(root,p),'utf8');
const page=read('governance-framework.html'), home=read('index.html'), main=read('assets/im.js'), js=read('assets/framework-publications.js'), gen=read('tools/build_pages.py'), map=read('sitemap.xml');
let count=0;
function check(name,condition){assert.ok(condition,name);count++;console.log('PASS '+name);}
const {active,start,end}=require('../assets/framework-publications.js');
for(const [name,time,want] of [['before',start-1,false],['start',start,true],['during',Date.parse('2026-12-20T12:00:00+01:00'),true],['last ms',end-1,true],['expiry',end,false],['after',end+1,false],['invalid',NaN,false]])check('date '+name,active(time)===want);
new vm.Script(main);new vm.Script(js);check('script syntax',true);
check('both links and editions',page.includes('https://draft2digital.com/book/4546957')&&page.includes('https://payhip.com/b/S8cYg')&&page.includes('Professional Reference Edition')&&page.includes('Complete Professional Edition'));
check('public boundary',page.includes('not independent reviews')&&page.includes('Private Master Edition is not offered')&&!page.includes('.zip"'));
check('campaign hidden by default',page.includes('data-framework-sale hidden')&&main.includes('data-framework-sale hidden'));
check('no duplicated date rules',!main.includes('2027-01-01T00:00:00+01:00'));
check('homepage and async refresh',home.includes('framework-publications.js?v=1')&&main.includes('framework-publications:rendered')&&js.includes('framework-publications:rendered'));
check('generator and sitemap',gen.includes("BASE+'governance-framework.html'")&&map.split('<loc>https://thearchitect-max.github.io/MyProjects/governance-framework.html</loc>').length===2);
let now=start+1000, timer, nodes=[{hidden:true}];const events={};
const doc={querySelectorAll:()=>nodes,addEventListener:(n,f)=>{events[n]=f;}};
const win={addEventListener:(n,f)=>{events[n]=f;},setTimeout:(f,ms)=>{timer={f,ms};}};
vm.runInNewContext(js,{document:doc,window:win,Date:{now:()=>now,parse:Date.parse}});
check('initial campaign shown',nodes[0].hidden===false);
check('expiry timer',timer.ms===end-now);
nodes=[{hidden:true}];events['framework-publications:rendered']();check('async render',nodes[0].hidden===false);
now=end;timer.f();check('expiry hides campaign',nodes[0].hidden===true);
console.log(count+' publication checks passed');
