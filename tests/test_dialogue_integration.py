"""Exercise the complete versioned audio loader with mocked browser speech."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
INIT=r'''
window.spoken=[];window.active=null;window.voices=[{name:'Microsoft Sonia Natural',lang:'en-GB',voiceURI:'sonia'},{name:'Microsoft Ryan Natural',lang:'en-GB',voiceURI:'ryan'}];
const fake=new EventTarget();Object.assign(fake,{paused:false,getVoices:()=>voices,cancel(){active=null},pause(){this.paused=true},resume(){this.paused=false},speak(u){active=u;spoken.push({text:u.text,voice:u.voice?.name||null,pitch:u.pitch,rate:u.rate});u.onstart?.()}});
Object.defineProperty(window,'speechSynthesis',{value:fake});window.SpeechSynthesisUtterance=function(text){this.text=text};window.finishSentence=()=>{const u=active;active=null;u.onend()};
'''
INTERVIEW='<h1>Page heading</h1><section class="interview-chapter"><h2>Chapter heading</h2><div class="exchange"><h3>Who is speaking?</h3><div class="answer"><p>THE ARCHITECT is speaking.</p><p>THE ARCHITECT is speaking.</p></div></div></section>'
ORDINARY='<h1>Page heading</h1><p>Ordinary portfolio narration.</p>'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=browser.new_page();passed=[];errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    # This runtime prohibits navigation; emulate script transport without changing source files.
    def setup(body):
        global page
        page.close();page=browser.new_page();page.on("pageerror",lambda e:errors.append(str(e)))
        page.set_content(f'<!doctype html><html lang="en"><head></head><body><main id="main">{body}</main></body></html>')
        page.add_script_tag(content=INIT)
        files={p.name:p.read_text() for p in (ROOT/'assets').glob('*.js')}
        page.evaluate("""files=>{
          const nativeAppend=Element.prototype.appendChild;
          let activeURL='';
          Object.defineProperty(document,'currentScript',{configurable:true,get:()=>({src:activeURL})});
          const run=(name,url)=>{activeURL=url;const s=document.createElement('script');s.textContent=files[name];nativeAppend.call(document.head,s);s.remove()};
          document.head.appendChild=function(node){if(node.tagName==='SCRIPT'&&node.src){const url=node.src,name=new URL(url).pathname.split('/').pop();queueMicrotask(()=>{if(files[name]){run(name,url);node.onload?.()}else node.onerror?.()});return node}return nativeAppend.call(this,node)};
          run('audio-player.js','https://fixture.test/MyProjects/assets/audio-player.js?v=music4');
        }""",files)
    def check(name,cond):
        assert cond,name;passed.append(name);print('PASS',name)
    setup(INTERVIEW);page.locator('.ta-dialogue-voices').wait_for();toggle=page.locator('.ta-read-toggle')
    check('versioned full loader installs dialogue',toggle.get_attribute('aria-label')=='Listen to interview')
    check('music controls retained',page.locator('.ta-music-toggle').count()==1 and page.locator('.ta-music-volume').count()==1)
    check('no automatic speech',page.evaluate('spoken.length')==0)
    toggle.click();check('female not overwritten by global male policy',page.evaluate('spoken[0].voice')=='Microsoft Sonia Natural')
    page.evaluate('finishSentence()');page.wait_for_timeout(450);check('answer uses male voice',page.evaluate('spoken[1].voice')=='Microsoft Ryan Natural')
    page.evaluate('finishSentence()');page.wait_for_timeout(250);check('duplicate answer text retained',page.evaluate('spoken[2].text===spoken[1].text'))
    page.evaluate('finishSentence()');check('only dialogue spoken',page.evaluate('spoken.length===3'))
    page.set_viewport_size({'width':390,'height':844});page.locator('summary').click();check('mobile voice selector visible',page.locator('.ta-dialogue-panel').is_visible())
    setup(ORDINARY);toggle=page.locator('.ta-read-toggle');toggle.wait_for();check('ordinary read mode retained',page.locator('.ta-dialogue-voices').count()==0 and toggle.get_attribute('aria-label')=='Read page aloud')
    toggle.click();check('ordinary male policy retained',page.evaluate('spoken[0].voice')=='Microsoft Ryan Natural' and page.evaluate('spoken[0].pitch')==.78)
    check('no uncaught browser errors',not errors);browser.close();print(f'{len(passed)}/{len(passed)} PASS — full loader, mocked speech')
