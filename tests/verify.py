"""Verify static source and Chromium rendering, optionally through a real local HTTP server."""
import argparse
import base64
import csv
import json
from pathlib import Path
from urllib.parse import urlparse, unquote
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PAGES = sorted(ROOT.glob('*.html')) + sorted((ROOT/'projects').glob('*.html'))
CSS = (ROOT/'assets/site.css').read_text()
JS = (ROOT/'assets/site.js').read_text()
PAINT = (ROOT/'assets/paint.js').read_text()
CORE = (ROOT/'assets/paint-core.js').read_text()
REPORT = ROOT/'tests/results.csv'
rows = []

def check(name, passed, detail=''):
    rows.append((name, 'PASS' if passed else 'FAIL', str(detail)))
    if not passed:
        print('FAIL',name,detail,flush=True)


def data_url(mime, content):
    if isinstance(content,str): content=content.encode()
    return 'data:'+mime+';base64,'+base64.b64encode(content).decode()


def source_checks():
    check('16 original URLs',len(PAGES)==16,len(PAGES))
    for path in PAGES:
        rel=str(path.relative_to(ROOT)); soup=BeautifulSoup(path.read_text(),'html.parser')
        check(rel+' semantic structure',len(soup.find_all('h1'))==1 and len(soup.find_all('main'))==1 and soup.html.get('lang')=='en' and bool(soup.title.string))
        ids=[t['id'] for t in soup.select('[id]')]
        check(rel+' unique IDs',len(ids)==len(set(ids)))
        check(rel+' no em dash','—' not in soup.get_text())
        check(rel+' no Persian script',not __import__('re').search(r'[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff]',soup.get_text()))
        for el in soup.select('a[href],link[href],script[src],img[src]'):
            value=el.get('href') or el.get('src'); u=urlparse(value)
            if u.scheme or u.netloc: continue
            target=(path.parent/unquote(u.path)).resolve() if u.path else path
            okay=target.is_file()
            if okay and u.fragment and target.suffix=='.html': okay=BeautifulSoup(target.read_text(),'html.parser').find(id=u.fragment) is not None
            check(rel+' destination '+value,okay)
        check(rel+' sized images',all(i.has_attr('alt') and i.has_attr('width') and i.has_attr('height') for i in soup.select('img')))
        check(rel+' controls labelled',all(bool(x.get_text(strip=True) or x.get('aria-label')) for x in soup.select('button,summary')))


def embedded_html(path):
    """Use exact source with asset transport inlined for environments blocking URL navigation."""
    soup=BeautifulSoup(path.read_text(),'html.parser')
    style=soup.new_tag('style'); style.string=CSS
    for asset in ('noise.svg','spray-can.svg'):
        style.string=style.string.replace("url('"+asset+"')",'url("'+data_url('image/svg+xml',(ROOT/'assets'/asset).read_bytes())+'")')
    soup.find('link',rel='stylesheet').replace_with(style)
    for link in soup.select('[data-optional-fonts]'): link.decompose()
    for script in soup.select('script'): script.decompose()
    for img in soup.select('img[src]'):
        img['src']=data_url('image/svg+xml',(path.parent/img['src']).read_bytes())
    return str(soup)


CONTRAST = r'''() => {
  const color = x => (x.match(/[\d.]+/g)||[]).map(Number);
  function lum(c) { const a=c.slice(0,3).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4}); return .2126*a[0]+.7152*a[1]+.0722*a[2]; }
  function background(el) { for(let n=el;n;n=n.parentElement){const c=color(getComputedStyle(n).backgroundColor);if(c.length===3||c[3]===1)return c;}return [23,24,23]; }
  const fail=[];
  for(const el of document.querySelectorAll('body *')) {
    if(el.closest('svg')||el.closest('.sr-only')||el.closest('canvas')||el.classList.contains('wall-tag')||el.classList.contains('skip')||!el.getClientRects().length)continue;
    if(!Array.from(el.childNodes).some(n=>n.nodeType===3&&n.textContent.trim()))continue;
    const s=getComputedStyle(el); if(s.visibility==='hidden'||s.display==='none'||s.opacity==='0')continue;
    const fg=color(s.color),bg=background(el); const a=lum(fg),b=lum(bg),ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
    const large=parseFloat(s.fontSize)>=24||(parseFloat(s.fontSize)>=18.66&&parseInt(s.fontWeight)>=700);
    if(ratio<(large?3:4.5))fail.push([el.tagName,el.textContent.trim().slice(0,55),ratio.toFixed(2),s.color,bg]);
  } return fail;
}'''


def browser_checks(args):
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=args.chromium,args=['--no-sandbox'])
        ctx=browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True)
        page=None; errors=[]; storage={}; viewport={'width':1440,'height':900}
        def load(path):
            nonlocal page,storage,viewport
            if page is not None:
                viewport=page.viewport_size
                if not args.url: storage=page.evaluate('window.__testStore || {}')
                page.close()
            page=ctx.new_page()
            page.set_viewport_size(viewport);page.set_default_timeout(4000)
            errors.clear();page.on('pageerror',lambda error: errors.append(str(error)))
            if args.url:
                page.goto(args.url.rstrip('/')+'/'+str(path.relative_to(ROOT)))
            else:
                page.set_content(embedded_html(path),wait_until='load')
                page.evaluate("""data=>{window.__testStore=data;Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>window.__testStore[k]??null,setItem:(k,v)=>window.__testStore[k]=String(v)}})}""",storage)
                for source in (JS,CORE,PAINT):page.add_script_tag(content=source)
            page.wait_for_function("!document.querySelector('.motion-control').hidden && !document.querySelector('.paint-tools').hidden")
        load(ROOT/'index.html')
        for width in [320,390,768,1024,1440]:
            page.set_viewport_size({'width':width,'height':900})
            for path in PAGES:
                name=str(path.relative_to(ROOT)); load(path)
                dims=page.evaluate('''() => ({viewport:innerWidth, document:document.documentElement.scrollWidth,body:document.body.scrollWidth})''')
                check(f'{name} {width}px overflow',dims['document']<=width+1 and dims['body']<=width+1,dims)
                check(f'{name} {width}px JS',not errors,errors[:])
                fail=page.evaluate(CONTRAST)
                check(f'{name} {width}px text contrast',not fail,fail[:5])
                menu=page.locator('.mobile-menu' if width<=1000 else '.desktop-more')
                menu.locator('summary').click(); check(f'{name} {width}px menu open',menu.evaluate('(x)=>x.open'))
                check(f'{name} {width}px menu fits',page.evaluate('document.documentElement.scrollWidth <= innerWidth+1'))
                page.keyboard.press('Escape'); check(f'{name} {width}px menu Escape',not menu.evaluate('(x)=>x.open'))
                if width==1440 and not args.url:
                    # The sandbox blocks browser URL navigation. Verify each link's native activation,
                    # then validate the exact local target separately in source_checks().
                    links=page.evaluate('''() => {const a=[...document.querySelectorAll('a[href]')];const received=[];function listen(e){const link=e.target.closest('a');if(link){e.preventDefault();received.push(link.getAttribute('href'));}}document.addEventListener('click',listen);a.forEach(x=>x.click());document.removeEventListener('click',listen);return {count:a.length,received:received.length};}''')
                    check(f'{name} anchor activations',links['count']==links['received'],links)
        page.set_viewport_size({'width':1440,'height':1000})
        load(ROOT/'projects.html')
        for label,n in [('Collaboration',2),('Networking',2),('Native apps',1),('Browser tools',1),('All',6)]:
            page.get_by_role('button',name=label,exact=True).click(); check('Filter '+label,page.locator('.project-entry:visible').count()==n,page.locator('#count').inner_text())
        page.locator('#project-search').fill('zzzzzz'); check('Filter empty state',page.locator('#empty-projects').is_visible())
        page.locator('#reset-filters').click(); check('Reset filters',page.locator('.project-entry:visible').count()==6)
        page.locator('#project-search').fill('Rust'); expected=sum('rust' in x.get_attribute('data-search').lower() for x in page.locator('.project-entry').all()); check('Technology search',page.locator('.project-entry:visible').count()==expected,expected)
        check('Page text non-selectable',page.locator('main').evaluate('(x)=>getComputedStyle(x).userSelect')=='none')
        check('Search input selectable',page.locator('#project-search').evaluate('(x)=>getComputedStyle(x).userSelect')=='text')
        check('Copy blocked for static text',page.locator('main').evaluate('(x)=>!x.dispatchEvent(new Event("copy",{bubbles:true,cancelable:true}))'))
        check('Input copy remains available',page.locator('#project-search').evaluate('(x)=>x.dispatchEvent(new Event("copy",{bubbles:true,cancelable:true}))'))
        page.locator('#command-open').click(); check('Command dialog opens',page.locator('#command-dialog').evaluate('(x)=>x.open'))
        page.locator('#command-query').fill('Rust'); check('Command search results',page.locator('#command-list li:visible').count()>0 and page.locator('#command-list li:visible').count()<16)
        page.locator('#command-query').fill('doesnotexist'); check('Command empty state',page.locator('#command-empty').is_visible())
        page.locator('#command-query').fill('Experience'); page.keyboard.press('ArrowDown'); check('Command keyboard selection',page.evaluate('document.activeElement.textContent.trim()')=='Experience')
        page.keyboard.press('Escape'); check('Command Escape closes',not page.locator('#command-dialog').evaluate('(x)=>x.open'))
        page.keyboard.press('Control+k'); check('Command keyboard shortcut',page.locator('#command-dialog').evaluate('(x)=>x.open')); page.locator('#command-close').click()
        page.locator('.diagram-play:visible').first.click(); check('Diagram flow starts',page.locator('.diagram.is-flowing').count()==1)
        page.locator('#motion-quick').click(); page.wait_for_function("document.querySelector('.diagram-play').disabled"); check('Motion toggle disables flow',page.locator('.diagram.is-flowing').count()==0); page.locator('#motion-quick').click()
        page.evaluate('window.scrollTo(0,document.documentElement.scrollHeight)'); page.wait_for_function("parseFloat(document.querySelector('.read-progress').style.getPropertyValue('--read'))>.9"); check('Reading progress',True)
        load(ROOT/'resume.html'); page.evaluate('window.print=()=>window.__printCalled=true'); page.locator('.print-control').click(); check('Print button invokes printing',page.evaluate('window.__printCalled===true'))
        check('PDF download exists',(ROOT/'assets/resume.pdf').read_bytes().startswith(b'%PDF'))
        load(ROOT/'index.html'); page.locator('.motion-control').click(); check('Motion toggle off',page.locator('html').get_attribute('data-motion')=='off'); load(ROOT/'projects.html'); check('Motion preference across pages',page.locator('html').get_attribute('data-motion')=='off'); page.locator('.motion-control').click()
        page.emulate_media(reduced_motion='reduce'); page.wait_for_function("document.documentElement.dataset.motion === 'off' && document.querySelector('.motion-control').disabled"); check('Reduced motion enforced',page.locator('html').get_attribute('data-motion')=='off' and page.locator('.motion-control').is_disabled()); page.emulate_media(reduced_motion='no-preference'); page.wait_for_function("!document.querySelector('.motion-control').disabled")
        load(ROOT/'index.html'); page.locator('#paint-open').click(); page.wait_for_timeout(300)
        check('Paint controls open',page.locator('#paint-panel').is_visible());check('Panel contrast',not page.evaluate(CONTRAST),page.evaluate(CONTRAST))
        page.locator('[data-ink=acid]').click();check('Color selection',page.locator('[data-ink=acid]').get_attribute('aria-pressed')=='true')
        page.locator('#brush-size').select_option('splash');check('Nozzle selection',page.locator('#brush-size').input_value()=='splash')
        def amount():return int(page.locator('#paint-count').inner_text().rstrip('%'))
        page.locator('#keyboard-spray').click();check('Keyboard stamp consumes paint',amount()<100,amount())
        page.wait_for_timeout(100);check('Visible canvas has pigment',page.locator('.spray-wall').evaluate('(c)=>c.getContext("2d").getImageData(0,0,c.width,c.height).data.some(x=>x!==0)'))
        page.locator('#clear-wall').click();check('Clear wall removes all pixels',page.locator('.spray-wall').evaluate('(c)=>!c.getContext("2d").getImageData(0,0,c.width,c.height).data.some(x=>x!==0)'))
        page.locator('#spray-toggle').click();check('Spray toggle off',not page.locator('body').evaluate('(x)=>x.classList.contains("spray-on")'));page.locator('#spray-toggle').click()
        page.keyboard.press('Escape');check('Paint controls Escape closes',not page.locator('#paint-panel').is_visible());check('Paint focus returns',page.evaluate('document.activeElement.id')=='paint-open')
        before=amount();page.mouse.move(24,240);page.mouse.down();page.mouse.move(24,450,steps=12);page.mouse.up();check('Global pointer spray consumes paint',amount()<before,amount())
        page.wait_for_timeout(200);before=amount();load(ROOT/'projects.html');check('Paint quantity persists',amount()==before,(before,amount()))
        page.locator('#paint-open').click();page.locator('#refill-quick').click();page.wait_for_function("!document.body.classList.contains('is-refilling')");check('Manual refill bounded',0<amount()-before<=26,(before,amount()))
        # Force a known empty reserve in the storage fixture, then reload the actual UI.
        if not args.url:page.evaluate("window.__testStore['jelo-v10:paint']='0'")
        else:page.evaluate("localStorage.setItem('jelo-v10:paint','0')")
        load(ROOT/'index.html');check('Empty reserve stays empty after reload',amount()==0,amount())
        for axis in ['x','y']:
            if axis=='y':
                if not args.url:page.evaluate("window.__testStore['jelo-v10:paint']='0'")
                else:page.evaluate("localStorage.setItem('jelo-v10:paint','0')")
                load(ROOT/'index.html')
            page.locator('#paint-open').click();page.wait_for_timeout(300);box=page.locator('#shake-pad').bounding_box();cx=box['x']+box['width']/2;cy=box['y']+box['height']/2
            page.mouse.move(cx,cy);page.mouse.down()
            for i in range(6):
                offset=85 if i%2==0 else 0
                page.mouse.move(cx+offset if axis=='x' else cx,cy+offset if axis=='y' else cy,steps=4)
                if i==3:check(axis+' two shakes do not refill',amount()==0,amount())
            page.mouse.up();page.wait_for_function("!document.body.classList.contains('is-refilling')");check(axis+' three shakes refill 23–26%',23<=amount()<=26,amount())
        page.keyboard.press('Escape');check('Interactive suite no JS errors',not errors,errors[:])
        page.set_viewport_size({'width':320,'height':640});load(ROOT/'index.html');page.locator('#paint-open').click();page.wait_for_timeout(250);check('Mobile controls fit',page.evaluate('document.documentElement.scrollWidth <= innerWidth+1') and page.locator('#paint-panel').evaluate('(x)=>x.scrollWidth<=x.clientWidth+1'));page.keyboard.press('Escape')
        page.locator('.skip').focus();check('Skip keyboard focus',page.locator('.skip').evaluate('(x)=>getComputedStyle(x).outlineStyle!=="none" && x.getBoundingClientRect().width>10'))
        if not args.url:
            touch_context=browser.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);touch=touch_context.new_page();touch.set_content(embedded_html(ROOT/'index.html'))
            for source in (JS,CORE,PAINT):touch.add_script_tag(content=source)
            check('Touch starts in reading mode',not touch.locator('body').evaluate('(x)=>x.classList.contains("touch-spray")'));touch.locator('#paint-open').tap();touch.locator('#spray-toggle').tap();touch.locator('#paint-close').tap();touch.touchscreen.tap(8,250);touch.touchscreen.tap(8,270);touch.touchscreen.tap(8,290);touch.wait_for_timeout(100);check('Touch paints with explicit mode',int(touch.locator('#paint-count').inner_text().rstrip('%'))<100 and touch.locator('.spray-wall').evaluate('(c)=>c.getContext("2d").getImageData(0,0,c.width,c.height).data.some(x=>x!==0)'));touch_context.close()
        load(ROOT/'index.html'); page.keyboard.press('p');check('P keyboard pauses spray',not page.locator('body').evaluate('(x)=>x.classList.contains("spray-on")'));page.keyboard.press('p');check('P keyboard enables spray',page.locator('body').evaluate('(x)=>x.classList.contains("spray-on")'))
        page.evaluate('window.scrollTo({top:500,behavior:"instant"})');page.wait_for_timeout(150);check('Floating bar stays visible on scroll',page.locator('.masthead').bounding_box()['y']<50)
        check('Flock has active animation',page.locator('.bg-halftone').evaluate('(x)=>getComputedStyle(x).animationName')=='flock-breathe');page.locator('#motion-quick').click();check('Motion off stops flock',page.locator('.bg-halftone').evaluate('(x)=>getComputedStyle(x).animationName')=='none');page.locator('#motion-quick').click()
        if not args.url:
            static=ctx.new_page();static.set_content(embedded_html(ROOT/'index.html'));check('No JS portfolio content visible',static.locator('h1').is_visible() and static.locator('.cover .actions a:visible').count()==2);check('No JS paint controls remain hidden',not static.locator('.paint-tools').is_visible());static.set_content(embedded_html(ROOT/'projects.html'));check('No JS all projects visible',static.locator('.project-entry:visible').count()==6);static.close()
        if args.previews:
            out=Path(args.previews); out.mkdir(parents=True,exist_ok=True)
            if not args.url:page.evaluate("window.__testStore['jelo-v10:paint']='100'")
            for filename,width,output in [('index.html',1440,'home-desktop.png'),('index.html',390,'home-mobile.png'),('projects.html',1440,'projects-desktop.png'),('projects/jelo-co-lab.html',1440,'case-study.png'),('resume.html',390,'resume-mobile.png')]:
                page.set_viewport_size({'width':width,'height':900}); load(ROOT/filename); page.evaluate("window.scrollTo({top:0,behavior:'instant'})"); page.wait_for_timeout(800); page.screenshot(path=str(out/output),full_page=False,animations='disabled')
        browser.close()

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--url',help='Use a running static HTTP origin; default uses embedded assets'); parser.add_argument('--chromium',default='/usr/bin/chromium'); parser.add_argument('--previews'); args=parser.parse_args()
    source_checks()
    try: browser_checks(args)
    except Exception as e: check('Browser suite completed',False,repr(e))
    with REPORT.open('w',newline='',encoding='utf-8') as f:
        writer=csv.writer(f); writer.writerow(['check','status','detail']); writer.writerows(rows)
    failures=sum(r[1]=='FAIL' for r in rows)
    print(f'{len(rows)-failures}/{len(rows)} checks passed; {failures} failures. {REPORT}')
    raise SystemExit(bool(failures))
