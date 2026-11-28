(() => {
  'use strict';
  const root = document.documentElement;
  const prefix = 'jelo-v10:'; // Keep existing motion preferences.
  const store = {
    get(key, fallback) { try { return localStorage.getItem(prefix + key) ?? fallback; } catch { return fallback; } },
    set(key, value) { try { localStorage.setItem(prefix + key, String(value)); } catch { /* The site still works without storage. */ } }
  };
  const menus = [...document.querySelectorAll('.menu')];
  menus.forEach(menu => menu.addEventListener('toggle', () => {
    if (menu.open) menus.filter(other => other !== menu).forEach(other => { other.open = false; });
  }));
  document.addEventListener('pointerdown', event => {
    menus.filter(menu => menu.open && !menu.contains(event.target)).forEach(menu => { menu.open = false; });
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') menus.filter(menu => menu.open).forEach(menu => {
      menu.open = false;
      menu.querySelector('summary').focus();
    });
  });
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const motion = document.querySelector('.motion-control');
  const quickMotion = document.querySelector('#motion-quick');
  let preference = store.get('motion', 'on');
  function syncMotion() {
    const off = reduced.matches || preference === 'off';
    root.dataset.motion = off ? 'off' : 'on';
    motion.textContent = reduced.matches ? 'Decorative motion: off (system)' : `Decorative motion: ${off ? 'off' : 'on'}`;
    motion.setAttribute('aria-pressed', String(!off));
    motion.disabled = reduced.matches;
    if (quickMotion) { quickMotion.setAttribute('aria-pressed',String(!off)); quickMotion.disabled = reduced.matches; quickMotion.title = reduced.matches ? 'Motion disabled by system' : off ? 'Enable decorative motion' : 'Disable decorative motion'; }
  }
  if (motion) {
    syncMotion(); motion.hidden = false;
    if (quickMotion) { quickMotion.hidden = false; quickMotion.addEventListener('click',()=>motion.click()); }
    motion.addEventListener('click', () => { preference = preference === 'off' ? 'on' : 'off'; store.set('motion', preference); syncMotion(); });
    reduced.addEventListener('change', syncMotion);
  }
  const bar = document.querySelector('.filter-bar');
  if (bar) {
    const entries = [...document.querySelectorAll('.project-entry')];
    const buttons = [...bar.querySelectorAll('[data-filter]')];
    const search = document.querySelector('#project-search');
    const empty = document.querySelector('#empty-projects');
    const count = document.querySelector('#count');
    let domain = 'All';
    function apply() {
      const query = search.value.trim().toLocaleLowerCase();
      let visible = 0;
      entries.forEach(entry => {
        entry.hidden = (domain !== 'All' && entry.dataset.domain !== domain) || !entry.dataset.search.toLocaleLowerCase().includes(query);
        if (!entry.hidden) visible++;
      });
      buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filter === domain)));
      count.textContent = `${visible} ${visible === 1 ? 'project' : 'projects'}`;
      empty.hidden = visible !== 0;
    }
    try {
      buttons.forEach(button => button.addEventListener('click', () => { domain = button.dataset.filter; apply(); }));
      search.addEventListener('input', apply);
      document.querySelector('#reset-filters').addEventListener('click', () => { domain = 'All'; search.value = ''; apply(); search.focus(); });
      const params = new URLSearchParams(location.search);
      if (params.has('q')) search.value = params.get('q');
      apply(); bar.hidden = false;
    } catch {
      entries.forEach(entry => { entry.hidden = false; });
      bar.hidden = true;
      document.querySelector('#filter-error').hidden = false;
    }
  }
  const print = document.querySelector('.print-control');
  if (print) { print.hidden = false; print.addEventListener('click', () => window.print()); }
  // Native command dialog: all destinations exist in HTML; search is a progressive enhancement.
  const command = document.querySelector('#command-dialog');
  const commandOpen = document.querySelector('#command-open');
  if (command && commandOpen && typeof command.showModal === 'function') {
    const query = document.querySelector('#command-query');
    const results = [...command.querySelectorAll('[data-command]')];
    const resultCount = document.querySelector('#command-count');
    const empty = document.querySelector('#command-empty');
    let previousFocus;
    function filterCommands() {
      const terms = query.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
      results.forEach(item => { item.hidden = !terms.every(term => item.dataset.command.includes(term)); });
      const count = results.filter(item => !item.hidden).length;
      resultCount.textContent = `${count} ${count === 1 ? 'destination' : 'destinations'}`;
      empty.hidden = count !== 0;
    }
    function showCommands() {
      if (command.open || document.querySelector('dialog[open]')) return;
      previousFocus = document.activeElement;
      menus.forEach(menu => menu.open = false);
      query.value = ''; filterCommands(); command.showModal(); query.focus();
    }
    commandOpen.hidden = false;
    commandOpen.addEventListener('click',showCommands);
    document.querySelector('#command-close').addEventListener('click',()=>command.close());
    command.addEventListener('close',()=>{ if(previousFocus?.isConnected) previousFocus.focus({preventScroll:true}); });
    query.addEventListener('input',filterCommands);
    query.addEventListener('keydown',event=>{
      if (event.key === 'ArrowDown') { const first=results.find(item=>!item.hidden); if(first){event.preventDefault(); first.querySelector('a').focus();} }
      if (event.key === 'Enter') { const first=results.find(item=>!item.hidden); if(first){event.preventDefault(); first.querySelector('a').click();} }
    });
    command.querySelector('#command-list').addEventListener('keydown',event=>{
      if (!['ArrowDown','ArrowUp'].includes(event.key)) return;
      const visible=results.filter(item=>!item.hidden).map(item=>item.querySelector('a'));
      const index=visible.indexOf(document.activeElement);
      if(index<0)return; event.preventDefault();
      const next=index+(event.key==='ArrowDown'?1:-1);
      if(next<0)query.focus(); else visible[Math.min(next,visible.length-1)]?.focus();
    });
    document.addEventListener('keydown',event=>{
      if ((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==='k') { if(document.querySelector('dialog[open]')&&!command.open)return; event.preventDefault(); if(command.open)command.close(); else showCommands(); }
    });
  }
  // One scheduled update per scroll frame; the line reports actual reading progress.
  const progress = document.querySelector('.read-progress');
  let frame = 0;
  function updateProgress() { frame=0; const max=root.scrollHeight-innerHeight; progress?.style.setProperty('--read', String(max>0?Math.max(0,Math.min(1,scrollY/max)):0)); }
  function scheduleProgress() { if(!frame)frame=requestAnimationFrame(updateProgress); }
  addEventListener('scroll',scheduleProgress,{passive:true}); addEventListener('resize',scheduleProgress,{passive:true}); scheduleProgress();
  const motionAllowed = ()=>!reduced.matches && root.dataset.motion!=='off';
  // Skip optional cross-document transitions when the visitor disables effects.
  for (const eventName of ['pageswap','pagereveal']) addEventListener(eventName,event=>{if(!motionAllowed())event.viewTransition?.skipTransition();});
  // Diagrams animate actual conceptual connections, never a fake live service.
  const flowButtons = [...document.querySelectorAll('.diagram-play')];
  function syncFlow() { flowButtons.forEach(button=>{ if(!motionAllowed()) { button.closest('.diagram').classList.remove('is-flowing'); button.querySelector('span').textContent='Animate flow'; } button.disabled=!motionAllowed(); button.title=motionAllowed()?'Animate the conceptual diagram':'Enable motion to animate this diagram'; }); }
  flowButtons.forEach(button=>{
    const diagram=button.closest('.diagram'); let timer;
    diagram.querySelectorAll('.diagram-mobile li').forEach((node,i)=>node.style.setProperty('--node',String(i)));
    button.hidden=false;
    button.addEventListener('click',()=>{
      if(!motionAllowed())return;
      clearTimeout(timer); diagram.classList.remove('is-flowing'); void diagram.offsetWidth; diagram.classList.add('is-flowing'); button.querySelector('span').textContent='Replay flow';
      timer=setTimeout(()=>{diagram.classList.remove('is-flowing');button.querySelector('span').textContent='Animate flow';},2100);
    });
  });
  new MutationObserver(syncFlow).observe(root,{attributes:true,attributeFilter:['data-motion']}); syncFlow();
  // Entering an editorial chapter gets one short accent, with no hidden content.
  if ('IntersectionObserver' in window) {
    const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){if(motionAllowed())entry.target.classList.add('motion-arrive');observer.unobserve(entry.target);}}),{threshold:.12});
    document.querySelectorAll('.section-heading,.work-band,.studio-promo,.chapter,.case-intro').forEach(el=>observer.observe(el));
  }
  // One short comic impact per actual action, never on a passive hover.
  document.addEventListener('click', event => {
    const control=event.target.closest('.button, .diagram-play, .icon-button, .paint-pill, .ink-choice');
    if(!motionAllowed() || !control || control.disabled) return;
    control.classList.remove('comic-hit'); void control.offsetWidth; control.classList.add('comic-hit');
    control.addEventListener('animationend',()=>control.classList.remove('comic-hit'),{once:true});
    if(!control.matches('.button.primary,.diagram-play,.paint-pill')) return;
    const r=control.getBoundingClientRect(), pop=document.createElement('span');
    pop.className='comic-impact'; pop.setAttribute('aria-hidden','true');
    pop.style.left=`${event.detail ? event.clientX : r.left+r.width/2}px`;
    pop.style.top=`${event.detail ? event.clientY : r.top+r.height/2}px`;
    pop.innerHTML='<svg viewBox="0 0 80 80" width="80" height="80"><path d="M40 1l4 24 17-17-8 24 26-4-24 13 24 12-26-3 8 24-17-17-4 23-5-23-17 17 8-24-25 3 23-12L1 28l25 4-8-24 17 17z" fill="none" stroke="currentColor" stroke-width="2.5"/></svg>';
    document.body.append(pop); setTimeout(()=>pop.remove(),420);
  });
  // Coherent pointer response is applied to the entire dot flock, not individual dots.
  let pointerFrame=0, px=0,py=0;
  addEventListener('pointermove',event=>{
    if(!motionAllowed() || event.pointerType==='touch')return;
    px=(event.clientX/Math.max(1,innerWidth)-.5)*16; py=(event.clientY/Math.max(1,innerHeight)-.5)*12;
    if(!pointerFrame)pointerFrame=requestAnimationFrame(()=>{pointerFrame=0;root.style.setProperty('--flock-x',`${px}px`);root.style.setProperty('--flock-y',`${py}px`);});
  },{passive:true});
  document.addEventListener('visibilitychange',()=>root.classList.toggle('page-hidden',document.hidden));
  // Owner requested non-selectable page text. Editing and downloaded files are unaffected.
  document.addEventListener('copy',event=>{if(!event.target.closest?.('input,textarea,[contenteditable=true]'))event.preventDefault();});
})();
