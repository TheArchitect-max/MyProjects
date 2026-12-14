/* Client-side interview playback. No audio files, service, or editorial generation. */
(()=>{'use strict';
const normalize=t=>String(t||'').replace(/\s+/gu,' ').trim();
const female=/\b(female|zira|samantha|victoria|karen|moira|serena|tessa|ava|allison|susan|hazel|aria|jenny|michelle|emma|olivia|sara|sarah|sophie|sonia|natasha|libby|joanna|amy|linda|heather|fiona|veena|catherine|katherine|anna|amelie|en-us-f|en-gb-f)\b/i;
const male=/\b(male|david|mark|guy|ryan|christopher|chris|eric|roger|davis|tony|jason|andrew|brian|thomas|alfie|elliot|ethan|noah|oliver|william|daniel|alex|arthur|fred|ralph|george|james|aaron|bruce|lee|henrik|mads|martin|peter|paul|michael|john|richard|robert|samuel|nathan|adam|jack|liam|owen|benjamin|charles|henry|en-us-m|en-gb-m)\b/i;
const key=v=>JSON.stringify([v.voiceURI||'',v.name||'',v.lang||'']);
const hint=v=>{const n=`${v.name||''} ${v.voiceURI||''}`,f=female.test(n),m=male.test(n);return f&&!m?'female':m&&!f?'male':'unknown'};
function available(voices,lang){
  const wanted=lang.toLowerCase(),base=wanted.split('-')[0],seen=new Set();
  return [...voices].filter(v=>{const k=key(v),l=String(v.lang||'').toLowerCase();if(l.split('-')[0]!==base||seen.has(k))return false;seen.add(k);return true}).sort((a,b)=>score(b)-score(a));
  function score(v){const l=v.lang.toLowerCase(),n=v.name||'';return (l===wanted?8:0)+(l==='en-gb'&&base==='en'?4:0)+(/natural|enhanced|premium|neural/i.test(n)?16:0)+(v.localService?2:0)}
}
function pair(voices,lang,choices={}){
  const list=available(voices,lang),find=k=>list.find(v=>key(v)===k),different=(a,b)=>a&&b&&key(a)!==key(b);
  let q=find(choices.Interviewer),a=find(choices.Answer);
  if(q&&a&&!different(q,a))a=undefined;
  if(!q&&!a){
    const f=list.find(v=>hint(v)==='female'),m=list.find(v=>hint(v)==='male');
    q=f||list.find(v=>!m||different(v,m))||m;a=m&&different(q,m)?m:undefined;
  }
  q=q||list.find(v=>hint(v)==='female'&&different(v,a))||list.find(v=>!a||different(v,a))||a;
  a=a||list.find(v=>hint(v)==='male'&&different(q,v))||list.find(v=>different(q,v))||q;
  const distinct=Boolean(different(q,a));
  return {list,Interviewer:q||null,Answer:a||null,distinct,preferred:distinct&&hint(q)==='female'&&hint(a)==='male'};
}
// Journal consumes the original interview answer selection; it never changes it.
const ANSWER_STORE='ta_portfolio_original_answer_voice_v2';
function captureAnswer(v){try{if(v&&hint(v)!=='female')localStorage.setItem(ANSWER_STORE,key(v));else localStorage.removeItem(ANSWER_STORE)}catch{}}
function journalNarrator(voices,lang){
  const list=available(voices,lang);
  let recorded='';try{recorded=localStorage.getItem(ANSWER_STORE)||''}catch{}
  const answer=recorded?list.find(v=>key(v)===recorded):pair(voices,lang).Answer;
  const narrator=answer&&hint(answer)!=='female'?answer:null;
  return {list:narrator?[narrator]:[],Answer:narrator};
}
function collectJournal(main,lang){
  // Read only the essay body, never masthead, landing page or editorial metadata.
  const article=main?.querySelector('article > .issue-prose');
  if(!article)throw Error('Open an individual journal article');
  const items=[];let turn=0;
  for(const el of article.querySelectorAll('h2,h3,h4,p,li,dt,dd')){
    if(el.closest('[aria-hidden="true"],[data-no-narration],nav,.article-disclosure,.issue-signature,aside,section[aria-labelledby="sources-heading"]')||el.matches('li')&&el.querySelector('ul,ol')||el.querySelector('a[href="/MyProjects/journal/"]'))continue;
    const parts=split(el.textContent,lang);if(!parts.length)continue;turn++;
    for(const text of parts)items.push({el,text,role:'Answer',turn});
  }
  if(!items.length)throw Error('Empty journal narration');
  return {items};
}

function split(text,lang){
  text=normalize(text);if(!text)return[];let sentences=[text];
  if(typeof Intl.Segmenter==='function'){try{const parts=[...new Intl.Segmenter(lang,{granularity:'sentence'}).segment(text)].map(x=>normalize(x.segment)).filter(Boolean);if(parts.join(' ')===text)sentences=parts}catch{}}
  const out=[];for(const sentence of sentences){let chunk='';for(const word of sentence.split(' ')){if(chunk&&chunk.length+1+word.length>220){out.push(chunk);chunk=''}chunk+=(chunk?' ':'')+word}if(chunk)out.push(chunk)}
  if(out.join(' ')!==text)throw new Error('Dialogue text coverage mismatch');return out;
}
function collect(main,lang){
  const chapters=[...main.querySelectorAll('section.interview-chapter')],out=[];let exchanges=0,turn=0;
  const hasText=el=>[...el.childNodes].some(n=>n.nodeType===3&&normalize(n.textContent));
  const requireStructure=(ok)=>{if(!ok)throw new Error('Unsupported interview exchange')};
  function readTable(wrapper,turn){
    const table=wrapper.children[0];
    requireStructure(wrapper.children.length===1&&!hasText(wrapper)&&table.matches('table.interview-table'));
    const [head,body]=table.children;
    requireStructure(table.children.length===2&&!hasText(table)&&head.matches('thead')&&body.matches('tbody'));
    requireStructure(head.children.length===1&&!hasText(head)&&head.children[0].matches('tr')&&body.children.length>0&&!hasText(body));
    const header=head.children[0],headers=[...header.children];
    requireStructure(headers.length===2&&!hasText(header)&&headers.every(c=>c.matches('th[scope="col"]')&&!c.children.length&&normalize(c.textContent)));
    add(header,'Answer',turn,headers.map(c=>normalize(c.textContent)).join('. ')+'.');
    for(const row of body.children){
      const cells=[...row.children];
      requireStructure(row.matches('tr')&&!hasText(row)&&cells.length===2&&cells[0].matches('th[scope="row"]')&&cells[1].matches('td')&&cells.every(c=>!c.children.length&&normalize(c.textContent)));
      add(row,'Answer',turn,normalize(cells[0].textContent)+': '+normalize(cells[1].textContent)+'.');
    }
  }
  for(const chapter of chapters){const rows=[...chapter.querySelectorAll('.exchange')];if(!rows.length)throw new Error('Empty interview chapter');
    for(const row of rows){const children=[...row.children],q=children[0],a=children[1];
      requireStructure(children.length===2&&q.matches('h3')&&a.matches('.answer')&&a.children.length&&!hasText(a));
      exchanges++;turn++;add(q,'Interviewer',turn);turn++;
      for(const block of a.children){
        if(block.matches('p'))add(block,'Answer',turn);
        else if(block.matches('div.interview-table-wrap'))readTable(block,turn);
        else throw new Error('Unsupported interview exchange');
      }
    }
  }
  if(!exchanges||exchanges!==main.querySelectorAll('.exchange').length)throw new Error('Incomplete interview coverage');return {items:out,exchanges,turns:turn};
  function add(el,role,turn,content=el.textContent){const parts=split(content,lang);if(!parts.length)throw new Error('Empty dialogue text');for(const text of parts)out.push({el,text,role,turn})}
}
function install({main,box,synth,narration,readToggle,readStatus,readStop,readRate,getRate,setRate,duck,unduck,speak,mode='interview'}){
  const journal=mode==='journal',journalLanding=journal&&!main?.querySelector('article > .issue-prose'),lang=document.documentElement.lang||'en',choices={};let voices=journal?journalNarrator([],lang):pair([],lang),utterance=null,error='',timer=0;
  const details=document.createElement('details');details.className='ta-dialogue-voices';details.innerHTML=journal?'<summary>Voice</summary><div class="ta-dialogue-panel"><label>Interview answer voice <select aria-label="Journal narrator voice"></select></label><small>Same synthetic answer voice as the interviews, selected automatically. Voice availability depends on the browser.</small></div>':'<summary>Voices</summary><div class="ta-dialogue-panel"><label>Interviewer <select aria-label="Interviewer voice"></select></label><label>THE ARCHITECT <select aria-label="THE ARCHITECT voice"></select></label><small>Browser-generated synthetic dialogue; not an original interview recording. Voice names are provider hints, not verified gender.</small></div>';
  const style=document.createElement('style');style.textContent='.ta-dialogue-voices{position:relative;text-transform:none;letter-spacing:0}.ta-dialogue-voices summary{cursor:pointer;padding:5px}.ta-dialogue-panel{position:absolute;right:0;bottom:calc(100% + 12px);width:min(300px,80vw);padding:10px;display:grid;gap:8px;background:#15110b;color:#ead9b5;border:1px solid #8b744b;border-radius:10px}.ta-dialogue-panel label{display:grid;gap:4px}.ta-dialogue-panel select{width:100%;max-width:100%}.ta-dialogue-panel small,.ta-dialogue-status{font:500 11px/1.35 system-ui,sans-serif;letter-spacing:0;text-transform:none}.ta-dialogue-status{max-width:200px;overflow-wrap:anywhere}@media(max-width:760px){.ta-dialogue-status{flex-basis:100%;max-width:none;text-align:center}.ta-dialogue-panel{right:auto;left:50%;transform:translateX(-50%)}}';document.head.appendChild(style);
  const selects=[...details.querySelectorAll('select')],roles=journal?['Answer']:['Interviewer','Answer'];const status=document.createElement('span');status.className='ta-dialogue-status';status.setAttribute('role','status');status.setAttribute('aria-live','polite');box.append(details,status);
  function describe(){if(error)return error;if(journalLanding)return 'Open an individual journal article to listen.';if(journal)return voices.Answer?'Journal · synthetic · '+voices.Answer.name:'Interview answer voice unavailable in this browser.';if(!voices.distinct)return voices.list.length?'Single voice available; both roles use it.':'No matching voices listed; browser default (single voice).';return voices.preferred?'Two-voice interview · synthetic':'Two distinct voices · gender not verified';}
  function refresh(){voices=journal?journalNarrator(synth.getVoices(),lang):pair(synth.getVoices(),lang,choices);for(let i=0;i<roles.length;i++){const s=selects[i],role=roles[i];s.replaceChildren();if(!voices.list.length){const o=document.createElement('option');o.textContent=journal?'Answer voice unavailable':'Browser default';s.append(o)}for(const v of voices.list){const o=document.createElement('option');o.value=key(v);o.textContent=`${v.name} (${v.lang})`;s.append(o)}if(voices[role])s.value=key(voices[role]);s.disabled=narration.speaking||voices.list.length<2}ui()}
  for(let i=0;i<roles.length;i++)selects[i].addEventListener('change',()=>{if(journal||narration.speaking)return;const role=roles[i],other=roles[1-i];choices[role]=selects[i].value;if(choices[other]===choices[role]||key(voices[other]||{})===choices[role])delete choices[other];error='';refresh()});
  function ui(){const running=narration.speaking&&!narration.paused,label=narration.speaking?(narration.paused?(journal?'Resume journal':'Resume interview'):(journal?'Pause journal':'Pause interview')):(journal?'Listen to journal':'Listen to interview');readToggle.setAttribute('aria-pressed',String(running));readToggle.setAttribute('aria-label',label);readToggle.title=label;if(journalLanding){readToggle.disabled=true;readToggle.setAttribute('aria-label','Open a journal article to listen');readToggle.title='Open a journal article to listen';readStop.disabled=true;readRate.disabled=true;}readToggle.querySelector('.ta-audio-icon').textContent=running?'Ⅱ':'▶';readStatus.textContent=narration.speaking?(narration.paused?'Resume':'Pause'):(journal?'Listen to journal':'Listen to interview');if(journalLanding)readStatus.textContent='Open article to listen';status.textContent=describe();for(const s of selects)s.disabled=narration.speaking||voices.list.length<2}
  function clear(){if(timer){clearTimeout(timer);timer=0}if(narration.active){narration.active.classList.remove('ta-narrating');narration.active=null}}
  function finish(){clear();utterance=null;narration.speaking=false;narration.paused=false;narration.items=[];narration.index=0;unduck();ui()}
  function stop(){narration.token++;utterance=null;synth.cancel();if(synth.paused)synth.resume();error='';finish()}
  function fail(message){error=message;utterance=null;narration.paused=true;unduck();ui()}
  function next(token){if(token!==narration.token||!narration.speaking||narration.paused||utterance)return;if(narration.index>=narration.items.length){finish();return}const item=narration.items[narration.index];if(journal&&!synth.getVoices().some(v=>key(v)===key(voices.Answer||{}))){fail('Interview answer voice unavailable. Restore the voice and resume.');return}clear();narration.active=item.el;item.el.classList.add('ta-narrating');const u=new SpeechSynthesisUtterance(item.text);utterance=u;u.lang=voices[item.role]?.lang||lang;u.rate=getRate();u.pitch=1;u.volume=1;if(voices[item.role])u.voice=voices[item.role];const current=()=>token===narration.token&&utterance===u;
    u.onstart=()=>{if(current()&&!narration.paused){if(!journal&&item.role==='Answer')captureAnswer(u.voice);duck()}};u.onend=()=>{if(!current())return;utterance=null;narration.index++;if(narration.index===narration.items.length){finish();return}if(!narration.paused)timer=setTimeout(()=>{timer=0;next(token)},narration.items[narration.index].turn===item.turn?180:350)};
    u.onerror=()=>{if(current())fail('Speech interrupted. Resume retries this sentence.')};try{speak(u)}catch{if(current())fail('Speech unavailable. Resume retries this sentence.')}
  }
  function start(){if(journalLanding)return;stop();try{narration.items=(journal?collectJournal(main,lang):collect(main,lang)).items}catch{error=journal?'Journal text could not be read completely.':'Interview structure could not be read completely.';ui();return}refresh();if(journal&&!voices.Answer){ui();return}narration.index=0;narration.speaking=true;narration.paused=false;ui();next(narration.token)}
  function pause(){if(!narration.speaking||narration.paused)return;narration.paused=true;if(timer){clearTimeout(timer);timer=0}if(utterance)synth.pause();unduck();ui()}
  function resume(){if(!narration.speaking||!narration.paused)return;narration.paused=false;error='';duck();ui();if(synth.paused||utterance)synth.resume();if(!utterance)next(narration.token)}
  readToggle.addEventListener('click',()=>!narration.speaking?start():narration.paused?resume():pause());readStop.addEventListener('click',stop);readRate.value=String(getRate());readRate.addEventListener('change',()=>{setRate(Math.min(1.3,Math.max(.8,Number(readRate.value)||.9)))});
  synth.addEventListener('voiceschanged',()=>{if(!narration.speaking)refresh()});window.addEventListener('pagehide',stop);refresh();return {stop};
}
window.__TA_INTERVIEW_DIALOGUE__={pair,collect,split,install,journalNarrator,collectJournal};
})();
