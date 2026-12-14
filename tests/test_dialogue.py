"""Chromium DOM + mocked Web Speech API; no actual voice/audio qualification."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
ROOT=Path(__file__).resolve().parents[1]
JS=(ROOT/'assets/interview-dialogue.js').read_text()
MOCK=r'''
window.voices=[{name:'Microsoft Sonia Natural',lang:'en-GB',voiceURI:'sonia'},{name:'Microsoft Ryan Natural',lang:'en-GB',voiceURI:'ryan'},{name:'French Female',lang:'fr-FR',voiceURI:'fr'}];
window.spoken=[];window.active=null;window.listeners={};
window.fake={paused:false,getVoices:()=>voices,addEventListener:(name,f)=>listeners[name]=f,cancel(){active=null},pause(){this.paused=true},resume(){this.paused=false}};
window.SpeechSynthesisUtterance=function(text){this.text=text};
window.finishSentence=()=>{const u=active;active=null;u.onend()};
window.failSentence=()=>{const u=active;active=null;u.onerror({error:'network'})};
window.narration={speaking:false,paused:false,items:[],index:0,active:null,token:0};window.ducks=0;window.rate=.9;
window.init=()=>__TA_INTERVIEW_DIALOGUE__.install({main:document.querySelector('main'),box:document.querySelector('.ta-audio'),synth:fake,narration,readToggle:document.querySelector('.ta-read-toggle'),readStatus:document.querySelector('.ta-read-status'),readStop:document.querySelector('.ta-read-stop'),readRate:document.querySelector('.ta-read-rate'),getRate:()=>rate,setRate:v=>rate=v,duck:()=>ducks++,unduck:()=>ducks--,speak:u=>{active=u;spoken.push({text:u.text,voice:u.voice?.name||null,rate:u.rate});u.onstart()}});
'''
BASE='''<!doctype html><html lang="en"><head></head><body><main>{}</main><div class="ta-audio"><button class="ta-read-toggle"><span class="ta-audio-icon"></span><span class="ta-read-status"></span></button><button class="ta-read-stop">Stop</button><select class="ta-read-rate"><option value="0.9">0.9</option><option value="1.15">1.15</option></select></div></body></html>'''
def fixture(counts):
    return ''.join('<section class="interview-chapter"><h2>Section heading</h2>'+''.join('<div class="exchange"><h3>Same question?</h3><div class="answer"><p>Repeated answer.</p><p>Another sentence.</p></div></div>' for _ in range(n))+'</section>' for n in counts)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    page=browser.new_page(); passed=[]
    def check(name, cond):
        assert cond,name;passed.append(name);print('PASS',name)
    def setup(html=fixture([1]),voices=None):
        page.set_content(BASE.format(html));page.add_script_tag(content=MOCK);page.add_script_tag(content=JS)
        if voices is not None: page.evaluate('(v)=>window.voices=v',voices)
        page.evaluate('init()')
    for name,counts in [('OME',[2,2,2,2,2,3,4]),('FusionLunar',[3,4,4,3,4,6,3,3,2,3,2,3,7])]:
        setup(fixture(counts));r=page.evaluate('()=>{const r=__TA_INTERVIEW_DIALOGUE__.collect(document.querySelector("main"),"en");return {pairs:r.exchanges,turns:r.turns,items:r.items.map(x=>[x.role,x.turn,x.text])}}')
        check(name+' synthetic structure',r['pairs']==sum(counts) and r['turns']==2*sum(counts) and len(r['items'])==3*sum(counts))
        check(name+' role/order/repetitions',all(r['items'][3*i:3*i+3]==[['Interviewer',2*i+1,'Same question?'],['Answer',2*i+2,'Repeated answer.'],['Answer',2*i+2,'Another sentence.']] for i in range(sum(counts))))
    setup();toggle=page.locator('.ta-read-toggle');stop=page.locator('.ta-read-stop')
    check('preferred voices',page.locator('.ta-dialogue-status').inner_text()=='Two-voice interview · synthetic')
    check('manual start only',page.evaluate('spoken.length')==0)
    toggle.click();check('question female',page.evaluate('spoken[0].voice')=='Microsoft Sonia Natural')
    page.evaluate('finishSentence()');toggle.click();page.wait_for_timeout(400);check('pause during gap',page.evaluate('spoken.length')==1)
    toggle.click();check('answer male',page.evaluate('spoken[1].voice')=='Microsoft Ryan Natural')
    toggle.click();check('pause during speech',page.evaluate('fake.paused && narration.paused'))
    page.evaluate('finishSentence()');toggle.click();check('resume after end while paused',page.evaluate('spoken[2].text')=='Another sentence.')
    page.evaluate('failSentence()');check('error holds without skipping',page.evaluate('narration.paused && narration.index===2') and 'retries' in page.locator('.ta-dialogue-status').inner_text().lower())
    toggle.click();check('resume retries same item',page.evaluate('spoken[3].text')=='Another sentence.')
    page.evaluate('finishSentence()');check('end resets controls',page.evaluate('!narration.speaking && !narration.paused'))
    toggle.click();page.evaluate('window.stale=active');stop.click();page.evaluate('stale.onend()');page.wait_for_timeout(400);check('stale callback ignored',page.evaluate('!narration.speaking && spoken.length===5'))
    setup(voices=[{'name':'Ryan','lang':'en-GB','voiceURI':'r'}]);check('one-voice warning','Single voice' in page.locator('.ta-dialogue-status').inner_text());toggle.click();check('single voice explicit fallback',page.evaluate('spoken[0].voice')=='Ryan')
    setup(voices=[]);check('no voices warning','No matching' in page.locator('.ta-dialogue-status').inner_text());page.evaluate("voices=[{name:'Emma',lang:'en-GB',voiceURI:'e'},{name:'George',lang:'en-GB',voiceURI:'g'}];listeners.voiceschanged()");check('late voices loaded','Two-voice' in page.locator('.ta-dialogue-status').inner_text())
    setup(voices=[{'name':'Voice 1','lang':'en-US','voiceURI':'one'},{'name':'Voice 2','lang':'en-US','voiceURI':'two'}]);check('unknown gender disclosure','gender not verified' in page.locator('.ta-dialogue-status').inner_text())
    page.locator('summary').click();page.locator('select[aria-label="Interviewer voice"]').select_option(index=1);toggle.click();page.evaluate('finishSentence()');page.wait_for_timeout(450);check('manual voice swap distinct',page.evaluate('spoken[0].voice!==spoken[1].voice && spoken[0].voice==="Voice 2"'))
    setup('<section class="interview-chapter"><div class="exchange"><h3>Question?</h3><div class="answer"><li>Bad</li></div></div></section>');toggle.click();check('unsupported structure fail closed',page.evaluate('spoken.length===0') and 'could not' in page.locator('.ta-dialogue-status').inner_text())
    # Synthetic long-form fixture: independent of published or withdrawn interviews.
    def evidence_table(headers, rows):
        return '<div class="interview-table-wrap"><table class="interview-table"><thead><tr>'+''.join('<th scope="col">'+h+'</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr><th scope="row">'+label+'</th><td>'+value+'</td></tr>' for label,value in rows)+'</tbody></table></div>'
    first=evidence_table(['Synthetic category','Count'],[('Group A','3'),('Group B','5'),('Unresolved','2'),('Total','10')])
    second=evidence_table(['Synthetic check','Outcome'],[('Check A','10/10 PASS'),('Check B','2/2 PASS'),('Check C','4/4 PASS'),('Check D','8/8 PASS')])
    main=fixture([3,3,3,4,3,3,4,2,3,3])
    marker='<p>Repeated answer.</p>'
    main=main.replace(marker,marker+first,1)
    pos=main.rindex(marker)+len(marker)
    main=main[:pos]+second+main[pos:]
    setup(main)
    result=page.evaluate('()=>{const r=__TA_INTERVIEW_DIALOGUE__.collect(document.querySelector("main"),"en");return {pairs:r.exchanges,turns:r.turns,items:r.items.map(x=>({role:x.role,turn:x.turn,text:x.text,tag:x.el.tagName}))}}')
    check('Long-form all 31 exchanges and 62 turns',result['pairs']==31 and result['turns']==62)
    spoken_rows={}
    for item in result['items']:
        if item['tag']=='TR':
            spoken_rows.setdefault(item['turn'],[]).append(item['text'])
    row_text=[' '.join(parts) for parts in spoken_rows.values()]
    check('Long-form both complete table readings',len(row_text)==2 and all(x in row_text[0] for x in ['Synthetic category. Count.','Group A: 3.','Group B: 5.','Unresolved: 2.','Total: 10.']) and all(x in row_text[1] for x in ['Synthetic check. Outcome.','Check A: 10/10 PASS.','Check B: 2/2 PASS.','Check C: 4/4 PASS.','Check D: 8/8 PASS.']))
    check('Long-form tables use creator role',all(i['role']=='Answer' for i in result['items'] if i['tag']=='TR'))
    page.locator('.ta-read-toggle').click();check('Long-form playback starts',page.evaluate('spoken.length===1 && narration.speaking'))
    setup('<section class="interview-chapter"><div class="exchange"><h3>Question?</h3><div class="answer"><div class="interview-table-wrap"><table class="interview-table"><tbody><tr><td>Malformed</td></tr></tbody></table></div></div></div></section>');page.locator('.ta-read-toggle').click();check('malformed table fails closed',page.evaluate('spoken.length===0') and 'could not' in page.locator('.ta-dialogue-status').inner_text())
    setup();check('long text exact split',page.evaluate('()=>{const s="A. A. "+"word ".repeat(150)+"end."; const p=__TA_INTERVIEW_DIALOGUE__.split(s,"en");return p.join(" ")===s.trim()&&p.every(x=>x.length<=220)}'))
    check('unspaced punctuation preserved',page.evaluate('()=>__TA_INTERVIEW_DIALOGUE__.split("Hello!Next?","en").join(" ")==="Hello!Next?"'))
    browser.close();print(f'{len(passed)}/{len(passed)} PASS — Chromium DOM, mocked speech engine')
