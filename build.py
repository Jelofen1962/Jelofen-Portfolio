"""Generate the portfolio from its source content and original diagrams."""
from pathlib import Path
from html import escape as E
import json
from art import art, tags

ROOT = Path(__file__).resolve().parent
D = json.loads((ROOT / 'content.json').read_text(encoding='utf-8'))
P, W, GH, LI = D['projects'], D['work'], D['GH'], D['LI']
PRIMARY = [('index.html','Home'),('projects.html','Projects'),('experience.html','Experience'),('resume.html','Résumé'),('contact.html','Contact')]
MORE = [('commercial.html','Commercial'),('engineering.html','Engineering'),('technologies.html','Technologies'),('lab.html','Lab'),('about.html','About')]
ICONS = {
    'Home': '<path d="m3 10 9-7 9 7v10a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1z"/>',
    'Projects': '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
    'Experience': '<rect x="3" y="7" width="18" height="14" rx="2"/><path d="M8 7V4h8v3M3 13h18m-11 0v2h4v-2"/>',
    'Résumé': '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6M8 13h8m-8 4h8"/>',
    'Contact': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    'Commercial': '<path d="M3 21V8l9-5 9 5v13M3 21h18M8 21v-8h8v8"/>',
    'Engineering': '<path d="m8 6-6 6 6 6m8-12 6 6-6 6m-2-15-4 18"/>',
    'Technologies': '<rect x="5" y="5" width="14" height="14" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3"/>',
    'Lab': '<path d="M9 3h6m-5 0v7l-6 9a1 1 0 0 0 1 2h14a1 1 0 0 0 1-2l-6-9V3M7 15h10"/>',
    'About': '<circle cx="12" cy="8" r="4"/><path d="M4 21v-2a6 6 0 0 1 6-6h4a6 6 0 0 1 6 6v2"/>',
    'Search': '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    'More': '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
    'Menu': '<path d="M4 6h16M4 12h16M4 18h16"/>',
    'Motion': '<path d="m13 2-9 12h7l-1 8 10-12h-7z"/>',
    'Arrow': '<path d="M5 12h14m-7-7 7 7-7 7"/>',
    'Play': '<path d="m7 4 14 8-14 8z"/>',
    'Paint': '<path d="m14 4 6 6-10 10H4v-6zM12 6l6 6M4 20l5-5"/>',
    'Download': '<path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/>',
    'GitHub': '<path d="M9 19c-4 1-4-2-6-2m12 4v-3a4 4 0 0 0-1-3c3-.3 6-1.5 6-6a5 5 0 0 0-1.3-3.5A5 5 0 0 0 18 2s-1 0-3.5 1.5a12 12 0 0 0-5 0C7 2 6 2 6 2a5 5 0 0 0-.7 3.5A5 5 0 0 0 4 9c0 4.5 3 5.7 6 6a4 4 0 0 0-1 3v3"/>',
}
def icon(name):
    return f'<svg class="ui-icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'

DOMAINS = {'jelo-co-lab':'Collaboration','jelopathy':'Collaboration','blackbox-share':'Networking','rwv':'Native apps','tab-guardian':'Browser tools','jelopad':'Networking'}

def a(url, label, cls='', external=False, download=False):
    attrs = (' target="_blank" rel="noopener noreferrer"' if external else '') + (' download' if download else '')
    symbol = icon('Download' if download else 'GitHub' if 'GitHub' in label else 'Arrow') if 'button' in cls or 'text-link' in cls else ''
    return f'<a href="{E(url)}" class="{cls}"{attrs}>{E(label)}{symbol}'+(' <span class="external-mark" aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span>' if external else '')+'</a>'

def project(p, base=''):
    return base+'projects/'+p['slug']+'.html'

def list_items(xs):
    return '<ul class="features">\n'+'\n'.join(f'  <li>{E(x)}</li>' for x in xs)+'\n</ul>\n'

def stack(xs):
    return '<ul class="stack">\n'+'\n'.join(f'  <li>{E(x)}</li>' for x in xs)+'\n</ul>\n'

def intro(title, desc):
    return f'<header class="chapter"><h1>{E(title)}</h1><p class="lead">{E(desc)}</p></header>'

def fig(p):
    key = p['diagram']; alt, drawing = art[key]
    mobile = ''.join(f'<li>{E(node)}</li>' for node in p['nodes'])
    return f'''<figure class="diagram diagram-{key}">
  <div class="artwork">
    <span class="sound-word" aria-hidden="true">{tags[key]}</span>
    <svg viewBox="0 0 720 380" width="720" height="380" role="img" aria-label="{E(alt)}">{drawing}</svg>
    <ol class="diagram-mobile" aria-label="Conceptual system components">{mobile}</ol>
  </div>
  <figcaption>{E(alt)} <span>Conceptual diagram.</span><button type="button" class="diagram-play" hidden>{icon('Play')}<span>Animate flow</span></button></figcaption>
</figure>'''

def related(url, title, description):
    labels = {'Contact':'Contact me','Résumé':'View résumé','Experience':'View employment history','Technologies':'View technical skills'}
    return f'<aside class="related"><div><h2>{E(title)}</h2><p>{E(description)}</p></div>{a(url,labels[title],"button")}</aside>\n'

def page(path, title, desc, body, active=None):
    base='../' if '/' in path else ''; active=active or path
    def navlink(item):
        href,label=item
        return f'<a href="{base+href}"'+(' aria-current="page"' if href==path else ' aria-current="location" class="current-section"' if href==active else '')+f'>{icon(label)}<span>{label}</span></a>'
    primary='\n'.join(map(navlink,PRIMARY)); more='\n'.join(map(navlink,MORE))
    commands=''.join(f'<li data-command="{E(label.lower())}">{navlink((href,label))}</li>' for href,label in PRIMARY+MORE)+''.join(f'<li data-command="{E((p["name"]+" "+" ".join(p["stack"])).lower())}">{a(project(p,base),p["name"])}</li>' for p in P)
    html=f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{E(desc)}">
  <meta name="theme-color" content="#171817">
  <title>{E(title)} | Amirreza Taati Vesal</title>
  <link rel="icon" href="{base}assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{base}assets/site.css">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700;800;900&amp;family=Inter:wght@400;500;600;700;800&amp;family=IBM+Plex+Mono:wght@500;600;700&amp;display=swap" data-optional-fonts>
  <script defer src="{base}assets/site.js"></script>
  <script defer src="{base}assets/paint-core.js"></script>
  <script defer src="{base}assets/paint.js"></script>
</head>
<body class="{'home' if path=='index.html' else 'inner'} page-{Path(path).stem}">
<a class="skip" href="#main">Skip to content</a>
<div class="site-atmosphere" aria-hidden="true"><div class="bg-gradient"></div><div class="bg-flock"><div class="bg-halftone"></div><div class="bg-specks"></div></div><canvas class="spray-wall"></canvas></div>
<header class="site-header">
  <div class="masthead wrap">
    <a class="wordmark" href="{base}index.html" aria-label="Jelofen1962 home">JELO<span>.</span></a>
    <nav class="desktop-nav" aria-label="Primary navigation">{primary}</nav>
    <details class="menu desktop-more"><summary>{icon("More")}<span>More</span></summary><nav aria-label="Additional pages">{more}</nav></details>
    <details class="menu mobile-menu"><summary aria-label="Menu">{icon("Menu")}<span>Menu</span></summary><nav aria-label="All pages">{primary}{more}</nav></details>
    <div class="nav-tools"><button type="button" id="command-open" class="icon-button" aria-label="Search all pages" title="Search pages (Ctrl+K)" hidden>{icon('Search')}</button><button type="button" id="motion-quick" class="icon-button" aria-label="Toggle decorative motion" title="Toggle decorative motion" hidden>{icon('Motion')}</button></div>
    <div class="paint-tools" hidden><button type="button" id="paint-open" class="paint-pill" aria-label="Graffiti controls" aria-expanded="false" aria-controls="paint-panel" title="Graffiti controls">{icon('Paint')}<span id="paint-count">100%</span></button></div>
    <div class="read-progress" aria-hidden="true"><i></i></div>
  </div>
  <section class="paint-panel" id="paint-panel" aria-labelledby="paint-title" hidden>
    <div class="paint-head"><div><p class="serial">INTERACTIVE WALL / 01</p><h2 id="paint-title">Make your mark.</h2></div><button type="button" id="paint-close" class="icon-button" aria-label="Close graffiti controls">×</button></div>
    <p class="paint-help">Drag over the page to spray behind the content. Shake left-right or up-down for three full cycles to recharge 23–26%.</p>
    <div class="paint-gauge" aria-hidden="true"><i></i></div>
    <div class="paint-actions"><button id="spray-toggle" type="button" class="button primary" aria-pressed="false">Enable spray</button><button type="button" id="refill-quick" class="button">Refill +23–26%</button></div>
    <div class="paint-settings"><fieldset><legend>Ink</legend><div class="ink-colors"><button class="ink-choice" type="button" data-ink="duo" aria-label="Mixed pink and green" aria-pressed="true"><i></i></button><button class="ink-choice" type="button" data-ink="pink" aria-label="Pink" aria-pressed="false"><i></i></button><button class="ink-choice" type="button" data-ink="acid" aria-label="Acid green" aria-pressed="false"><i></i></button><button class="ink-choice" type="button" data-ink="paper" aria-label="Paper white" aria-pressed="false"><i></i></button></div></fieldset><label for="brush-size">Nozzle<select id="brush-size"><option value="fine">Fine</option><option value="wide" selected>Wide</option><option value="splash">Splash</option></select></label></div>
    <button class="shake-pad" id="shake-pad" type="button" aria-label="Shake here horizontally or vertically, or press to refill">{icon('Motion')}<span>Shake zone <strong id="shake-count">0/3</strong></span></button>
    <div class="paint-actions"><button id="keyboard-spray" type="button" class="button">Stamp ink</button><button id="clear-wall" type="button" class="button">Clear wall</button></div><p class="paint-hint" id="touch-hint">Press P to toggle spray. Esc closes controls.</p>
  </section>
  <span class="sr-only" id="site-paint-level" role="meter" aria-label="Paint remaining" aria-valuemin="0" aria-valuemax="100" aria-valuenow="100">100%</span><span class="sr-only" id="site-paint-message" role="status"></span><div class="shake-tooltip" hidden aria-live="polite">Shake to refill</div>
</header>
<main class="wrap" id="main" tabindex="-1">
{body}
</main>
<footer class="site-footer wrap">
  <div><a class="wordmark" href="{base}index.html" aria-label="Jelofen1962 home">JELO<span>.</span></a><p>Amirreza Taati Vesal<br>Software developer · Tehran, Iran</p></div>
  <nav aria-label="Footer">{a(base+'projects.html','Projects')}{a(base+'resume.html','Résumé')}{a(base+'contact.html','Contact')}{a(GH,'GitHub',external=True)}{a(LI,'LinkedIn',external=True)}</nav>
  <div class="footer-tools"><button type="button" class="motion-control" aria-pressed="true" hidden>Decorative motion: on</button><span class="edition">Portfolio / Vol. 11</span></div>
</footer>
<dialog id="command-dialog" aria-labelledby="command-title">
  <div class="command-head"><h2 id="command-title">Jump to a page</h2><button class="button" id="command-close" type="button">Close</button></div>
  <label for="command-query">Find a page, project or technology</label>
  <input id="command-query" type="search" placeholder="Try Rust or Experience" autocomplete="off">
  <p id="command-count" role="status">16 destinations</p>
  <ul id="command-list">{commands}</ul>
  <p id="command-empty" hidden>No matching destinations. Try another word.</p>
</dialog>
</body>
</html>
'''
    (ROOT/path).write_text(html,encoding='utf-8')


def home():
    p=P[0]; q=P[2]
    index='\n'.join(f'<li><span class="serial">{P.index(x)+1:02}</span><div><h3>{a(project(x),x["name"])}</h3><p>{E(x["lead"])}</p></div><span class="index-domain">{E(DOMAINS[x["slug"]])}</span></li>' for x in [P[1],P[3],P[4],P[5]])
    careers='\n'.join(f'<li><span>{E(w[2])}</span><h3>{E(w[0])}</h3><p>{E(w[1])}</p></li>' for w in W)
    body=f'''<section class="cover" aria-labelledby="cover-title">
  <div class="cover-copy">
    <p class="cover-issue" aria-hidden="true"><span>VOL. 11</span><span>THE DEVELOPER COMIC</span></p>
    <p class="cover-role"><span class="role-dot" aria-hidden="true"></span> Software developer / Tehran, Iran</p>
    <h1 id="cover-title"><span class="sr-only">Amirreza </span><img src="assets/name-tag.svg" alt="" width="872" height="202" fetchpriority="high"><span class="surname">Taati Vesal</span></h1>
    <p class="lead">I build full-stack applications, backend services and tools for real-time collaboration and business automation.</p>
    <div class="actions">{a('projects.html','View software projects','button primary')}{a('resume.html','Read my résumé','button')}</div>
  </div>
  <article class="cover-feature">
    <div class="panel-kicker"><span>Featured project</span><span class="serial">01 / 06</span></div>
    {fig(p)}
    <div class="cover-feature-copy"><h2>{a(project(p),p['name'])}</h2><p>{E(p['lead'])}</p>{a(project(p),'How shared editing works','text-link')}</div>
  </article>
</section>
<section class="work-section" aria-labelledby="work-title">
  <div class="section-heading"><h2 id="work-title">Selected work</h2>{a('projects.html','All six projects','text-link')}</div>
  <article class="spotlight"><div class="spotlight-copy"><span class="serial">03 / NETWORKING</span><h3>{a(project(q),q['name'])}</h3><p>{E(q['intro'])}</p><p>Resumable uploads and streamed ZIP downloads are part of the documented design.</p>{a(project(q),'Read the file transfer design','button')}</div>{fig(q)}</article>
  <ol class="project-index">{index}</ol>
</section>
<section class="work-band"><div><p class="serial">Commercial work</p><h2>Software for daily operations</h2></div><div><p>I develop internal software at Parin Sanat Pasargad. My work includes data analysis, web automation and tools for managing e-commerce catalogs.</p>{a('commercial.html','Business automation case files','button primary')}</div></section>
<section class="career-preview"><div class="section-heading"><h2>Career chapters</h2>{a('experience.html','Full employment history','text-link')}</div><ol>{careers}</ol></section>
<section class="studio-promo"><div><p class="serial">THE WALL / YOUR TURN</p><h2>Leave a mark.</h2><p>Spray the comic wall, change your nozzle, and shake the can to build up paint again.</p></div><button type="button" id="open-studio" class="button primary" hidden>{icon("Paint")}<span>Graffiti controls</span></button><noscript><p>Graffiti painting requires JavaScript.</p></noscript></section>'''
    page('index.html','Software development','Full-stack software, backend systems and automation by Amirreza Taati Vesal.',body)


def projects():
    entries=[]
    for i,p in enumerate(P,1):
        entries.append(f'''<article class="project-entry" data-domain="{E(DOMAINS[p['slug']])}" data-search="{E(' '.join([p['name'],p['lead'],*p['stack']]))}">
  <div class="project-description"><span class="serial">{i:02} / {E(DOMAINS[p['slug']])}</span><h2>{a(project(p),p['name'])}</h2><p>{E(p['lead'])}</p>{stack(p['stack'][:4])}{a(project(p),'Read the case study','text-link')}</div>
  {fig(p)}
</article>''')
    filters=''.join(f'<button type="button" data-filter="{E(x)}" aria-pressed="{str(x=="All").lower()}">{E(x)}</button>' for x in ['All','Collaboration','Networking','Native apps','Browser tools'])
    body=intro('Projects','Six public repositories documented in the November 2026 portfolio scan. Browse by engineering domain or technology.')+f'''<section aria-label="Project directory">
  <div class="filter-bar" hidden><label for="project-search">Search projects or technologies</label><input id="project-search" type="search" placeholder="e.g. Rust"><div class="filter-buttons" role="group" aria-label="Filter by domain">{filters}</div><p id="count" role="status">6 projects</p></div>
  <div id="project-results">{''.join(entries)}</div>
  <div id="empty-projects" class="empty-state" hidden><h2>No matching projects</h2><p>Try a different search or show all domains.</p><button type="button" id="reset-filters" class="button primary">Reset filters</button></div>
  <p id="filter-error" role="status" hidden>Filtering could not start. All projects are shown.</p>
</section><p class="source-note">The original scan reported 13 public repositories; this selection covers six. {a(GH,'Full GitHub profile',external=True)}</p>'''
    page('projects.html','Projects','Six documented public repositories.',body)


def case_studies():
    headings=[('Resolving concurrent changes','Recovering shared workspaces'),('Messages and local history','Room access and session limits'),('Resuming transfers','Serving files on a trusted LAN'),('From web app to native runtime','Build targets and packaging'),('Which tabs need protection?','Where the browser API stops'),('Mapping alternative inputs','Communicating with the console')]
    for i,p in enumerate(P):
        h1,h2=headings[i]; fs=p['features']
        text=f'<section class="narrative" id="implementation"><h2>{h1}</h2>{list_items(fs[:2])}</section>'
        second=f'<section class="narrative"><h2>{h2}</h2>{list_items(fs[2:])}</section>'
        drawing=fig(p)
        variants=[f'<div class="case-grid">{drawing}{text}</div>{second}',f'<div class="case-grid alternate">{text}{drawing}</div>{second}',f'<div class="case-grid alternate">{text}{drawing}</div>{second}',f'{drawing}<div class="case-columns">{text}{second}</div>',f'{text}{drawing}{second}',f'<div class="case-grid">{drawing}{text}</div>{second}']
        prev=P[i-1] if i>0 else None; nxt=P[i+1] if i<len(P)-1 else None
        sequential=(a(prev['slug']+'.html','Previous: '+prev['name'],'button') if prev else a('../projects.html','Project directory','button'))+(a(nxt['slug']+'.html','Next: '+nxt['name'],'button primary') if nxt else a('../projects.html','Back to all projects','button primary'))
        chapter_index=''.join('<li>'+ (a(x['slug']+'.html',x['name']) if x!=p else '<strong aria-current="page">'+E(x['name'])+'</strong>')+'</li>' for x in P)
        body=f'''<nav class="breadcrumbs" aria-label="Breadcrumb">{a('../projects.html','Projects')} <span aria-hidden="true">/</span> <span>{E(p['name'])}</span></nav>
<header class="case-intro"><div><p class="serial">CASE {i+1:02} / {E(p['kind'])}</p><h1>{E(p['name'])}</h1><p class="lead">{E(p['lead'])}</p></div><div><p>{E(p['intro'])}</p>{a(GH+'/'+p['repo'],'Source on GitHub','button primary',external=True)}{a(GH+'/'+p['repo']+'/releases','Release packages','text-link',external=True) if i==5 else ''}</div></header>
<section class="focus-note"><h2>Engineering focus</h2><p>{E(p['focus'])}</p></section>
<div class="case-body case-{p['diagram']}">{variants[i]}</div>
<aside class="boundary"><h2>{'Security boundary' if i in (1,2) else 'Project notes'}</h2><p>{E(p['note'])}</p></aside>
<section class="tooling"><h2>Tools used</h2>{stack(p['stack'])}{a('../technologies.html','Technology inventory','text-link')}</section>
<nav class="case-end" aria-label="Previous and next projects">{sequential}</nav>
<nav class="chapter-index" aria-label="Project chapter index"><h2>All projects</h2><ol>{chapter_index}</ol></nav>
{related('../contact.html','Contact','Questions about this project or my engineering work?')}'''
        page(project(p),p['name'],p['lead'],body,'projects.html')


def other_pages():
    body=intro('Experience','I started in web design, moved into freelance full-stack work and now develop internal business software.')+'<section class="timeline">'+''.join(f'<article><div class="timeline-date"><span class="serial">{len(W)-i:02}</span><p>{E(w[2])}</p><p>{E(w[3])}</p></div><div><h2>{E(w[0])}</h2><p class="company">{E(w[1])}</p><p>{E(w[4])}</p>{list_items(w[5])}{a("https://parinsanat.com","Company website","text-link",external=True) if i==0 else ""}</div></article>' for i,w in enumerate(W))+'</section><p class="source-note">Dates are approximate Gregorian conversions. Some roles overlap; durations should not be added together. The résumé reports about three years of experience.</p>'+related('resume.html','Résumé','Download or print the professional profile.')+related('contact.html','Contact','Discuss engineering roles and collaboration.')
    page('experience.html','Experience','Four professional roles.',body)
    body=intro('Commercial work','At Parin Sanat Pasargad, I work on web automation and data-processing tools for business operations.')+'<aside class="boundary"><h2>Case study scope</h2><p>These seven project areas come from project discussions. Implementation and production deployment status remain unconfirmed; no proprietary code or customer data is published here.</p></aside><section class="workflow-list">'+''.join(f'<article><span class="serial">{i:02}</span><div><h2>{E(t)}</h2><p>{E(d)}</p></div><p class="index-domain">{E(s)}</p></article>' for i,(t,d,s) in enumerate(D['commercial'],1))+'</section>'+related('experience.html','Experience','See the professional roles behind the work.')
    page('commercial.html','Commercial work','Seven business automation project areas.',body)
    body=intro('Engineering','Technical problems that connect my public projects.')+''.join(f'<section class="engineering-row"><div><h2>{E(t)}</h2><p>{E(d)}</p>{a(project(p),p["name"],"text-link")}</div>{fig(p)}</section>' for p,t,d in [(P[0],'Shared state','Operational transformation addresses concurrent document edits. The project also documents workspace reconciliation, offline recovery and role-based permissions.'),(P[2],'File streaming','Chunked uploads allow resumable transfers. Streamed ZIP downloads and filesystem monitoring are part of the documented file service.'),(P[3],'Native runtimes','RWV uses native webview integrations instead of bundling Chromium. Platform-specific runtimes and build tooling determine the target package.'),(P[1],'Local persistence','Jelopathy combines local SQLite storage with real-time messaging through a relay. The application is not end-to-end encrypted.')])+related('technologies.html','Technologies','See the tools and concepts behind the work.')
    page('engineering.html','Engineering','Technical comparison across documented projects.',body)
    def skill(x):
        evidence=[p for p in P if x.casefold() in [s.casefold() for s in p['stack']]]
        return f'<li><strong>{E(x)}</strong>'+(' <span class="skill-evidence">'+', '.join(a(project(p),p['name']) for p in evidence)+'</span>' if evidence else '')+'</li>'
    body=intro('Technologies','Thirty technologies from my résumé, followed by engineering concepts documented in my projects. Proficiency ratings are self-reported.')+'<section class="skills">'+''.join(f'<article><h2>{E(k)} <span class="serial">{len(v):02}</span></h2><ul class="skill-list">{"".join(skill(x) for x in v)}</ul></article>' for k,v in D['levels'].items())+'</section><section class="section"><h2>Project-documented experience</h2><p>These domains show exposure, not independently assessed proficiency.</p><dl class="domain-list">'+''.join(f'<div><dt>{E(t)}</dt><dd>{E(d)}</dd></div>' for t,d in D['domains'])+'</dl></section><section class="section"><h2>Additional résumé concepts</h2>'+stack(['Event-driven systems','MVVM','Responsive design','Zustand / Redux','Hive database','Web protocols','Web performance optimization','WebSocket'])+'</section>'
    page('technologies.html','Technologies','Self-reported and project-documented skills.',body)
    body=intro('Lab','Three independent projects explore device input, browser behavior and native packaging.')+''.join(f'<section class="engineering-row lab-row"><div><h2>{E(t)}</h2><p>{E(d)}</p>{a(project(p),p["name"],"text-link")}</div>{fig(p)}</section>' for p,t,d in [(P[5],'Alternative input','JeloPad maps keyboard, mouse and browser inputs to four virtual controller ports. It extends an existing remote gamepad concept; attribution is in the repository.'),(P[4],'Browser behavior','Tab Guardian combines browser-side protection rules with an optional Windows helper. Browser APIs limit which tab closures can be intercepted.'),(P[3],'Packaging without bundled Chromium','RWV turns a web application into a native webview app using platform-specific tooling.')])
    page('lab.html','Lab','Independent software experiments.',body)
    body=intro('About me','I’m a software developer based in Tehran, Iran, with about three years of reported professional experience.')+'''<section class="about-layout"><div class="name-sheet"><img src="assets/name-tag.svg" width="872" height="202" alt="Amirreza" fetchpriority="high"><h2>Jelofen1962</h2><p>Amirreza Taati Vesal</p></div><div><h2>What I work on</h2><p>I started in web design, then developed full-stack applications for freelance clients. At Parin Sanat Pasargad, I build internal software and automate repetitive tasks. Outside work, I explore synchronization, native applications, file transfers and networking.</p><p>My primary tools include JavaScript, TypeScript, Python, Node.js, React and Next.js. I also work on projects involving Rust and native webviews.</p><h2>Background</h2><dl class="domain-list"><div><dt>Education</dt><dd>Mathematics and Physics Diploma</dd></div><div><dt>Languages</dt><dd>Persian; native-level English (self-reported)</dd></div><div><dt>Location</dt><dd>Tehran, Iran</dd></div></dl></div></section>'''+related('experience.html','Experience','Read the employment history.')
    page('about.html','About','Background and professional focus.',body)
    body=intro('Résumé','Public professional profile. Download the PDF or plain-text version, or print directly.')+f'<div class="actions resume-actions">{a("assets/resume.pdf","Download résumé PDF","button primary",download=True)}{a("assets/resume.txt","Download plain text","button",download=True)}<button type="button" class="button print-control" hidden>Print / save PDF</button></div><article class="resume-paper"><h2>Amirreza Taati Vesal</h2><p>Full-stack software developer | Backend, automation and systems development</p><p>Tehran, Iran · {a(GH,"GitHub / Jelofen1962",external=True)} · {a(LI,"LinkedIn",external=True)}</p><h3>Experience</h3>'+''.join(f'<section><h4>{E(w[0])} / {E(w[1])}</h4><p>{E(w[2])}</p><p>{E(w[4])}</p>{list_items(w[5])}</section>' for w in W)+'<h3>Selected projects</h3>'+''.join(f'<p><strong>{a(GH+"/"+p["repo"],p["name"],external=True)}</strong>: {E(p["lead"])}</p>' for p in P)+'<h3>Technical skills (self-reported)</h3>'+''.join(f'<p><strong>{E(k)}:</strong> {E(", ".join(v))}</p>' for k,v in D['levels'].items())+'<h3>Education and languages</h3><p>Mathematics and Physics Diploma. Native-level English (self-reported).</p><p class="source-note">Dates and ratings are from the November 2026 résumé scan.</p></article>'
    page('resume.html','Résumé','Print-ready public résumé.',body)
    body=intro('Contact','For engineering roles, collaboration or project questions, contact me through my professional profiles.')+f'<section class="contact-layout"><article><h2>Professional messages</h2><p>Amirreza Taati Vesal</p>{a(LI,"Message on LinkedIn","button primary",external=True)}</article><article><h2>Software and repositories</h2><p>Jelofen1962</p>{a(GH,"View GitHub profile","button",external=True)}</article></section><p class="source-note">Based in Tehran, Iran.</p>'
    page('contact.html','Contact','GitHub and LinkedIn contact links.',body)

if __name__=='__main__':
    home(); projects(); case_studies(); other_pages()
    print('Generated 16 portfolio pages.')
