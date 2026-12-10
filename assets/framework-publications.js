/* December promotion is presentation-only; the seller determines actual price.
 * Ends at 00:00 on 1 January 2027 in Europe/Amsterdam. */
(function(){
  'use strict';
  const start=Date.parse('2026-12-10T00:00:00+01:00');
  const end=Date.parse('2027-01-01T00:00:00+01:00');
  const active=now=>Number.isFinite(now)&&now>=start&&now<end;
  if(typeof module==='object'&&module.exports){module.exports={active,start,end};return;}
  function refresh(){document.querySelectorAll('[data-framework-sale]').forEach(node=>{node.hidden=!active(Date.now());});}
  refresh(); window.addEventListener('pageshow',refresh); document.addEventListener('visibilitychange',refresh); document.addEventListener('framework-publications:rendered',refresh);
  function schedule(){const now=Date.now();const next=now<start?start:now<end?end:null;if(next!==null){window.setTimeout(()=>{refresh();schedule();},Math.min(next-now,2147483647));}}
  schedule();
})();
