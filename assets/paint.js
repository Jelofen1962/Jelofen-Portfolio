/* A single canvas and a shared paint reserve for every portfolio page. */
(() => {
  'use strict';
  const core=window.JeloPaintCore;
  const $=id=>document.getElementById(id);
  const wall=document.querySelector('.spray-wall'),ctx=wall?.getContext('2d');
  const panel=$('paint-panel'), open=$('paint-open'), toggle=$('spray-toggle'), refill=$('refill-quick');
  if(!core||!ctx||!panel||!open||!toggle||!refill)return;
  const {clamp,readPaint,refillAmount,ShakeTracker}=core;
  const fine=matchMedia('(hover:hover) and (pointer:fine)');
  const reduced=matchMedia('(prefers-reduced-motion:reduce)');
  const store={get(key,fallback){try{return localStorage.getItem('jelo-v10:'+key)??fallback;}catch{return fallback;}},set(key,value){try{localStorage.setItem('jelo-v10:'+key,String(value));}catch{}}};
  const tracker=new ShakeTracker();
  const palette={duo:['#ff76bd','#d3ff63'],pink:['#ff76bd','#e54b98'],acid:['#d3ff63','#a9ce4f'],paper:['#f7f1e4','#b9bbae']};
  const nozzles={fine:{size:39,cost:.26,spacing:9},wide:{size:70,cost:.46,spacing:13},splash:{size:112,cost:.78,spacing:19}};
  let ink=store.get('ink','duo'), nozzle=store.get('nozzle','wide');
  if(!palette[ink])ink='duo';if(!nozzles[nozzle])nozzle='wide';
  let paint=readPaint(store.get('paint','100'));
  let active=fine.matches&&store.get('spray','on')!=='off';
  let drawing=null, lastPoint=null, holdTimer=0, frame=0, saveTimer=0, refillFrame=0, recharge=null;
  let width=0,height=0,tipTimer=0,gestureTimer=0,keyboardIndex=0,shakePointer=null,shakeDragged=false;
  const marks=[],brushes=new Map();
  const paintLabel=$('paint-count'),gauge=panel.querySelector('.paint-gauge i'),meter=$('site-paint-level'),status=$('site-paint-message');
  const pad=$('shake-pad'), tip=document.querySelector('.shake-tooltip'), stampButton=$('keyboard-spray');
  const motion=()=>!reduced.matches&&document.documentElement.dataset.motion!=='off';
  function save(){store.set('paint',paint.toFixed(3));}
  function update(message){
    const n=Math.ceil(paint-1e-8), value=clamp(n,0,100);
    paintLabel.textContent=`${value}%`;open.setAttribute('aria-label',`Graffiti controls, ${value}% paint remaining`);
    meter.setAttribute('aria-valuenow',String(value));meter.textContent=`${value}%`;
    gauge.style.setProperty('--paint',`${paint}%`);open.style.setProperty('--paint',`${paint}%`);
    refill.disabled=paint>=99.999||!!recharge;stampButton.disabled=paint<=0||!!recharge;
    refill.textContent=recharge?'Recharging…':'Refill +23–26%';
    document.body.classList.toggle('can-empty',paint<=0);
    document.body.classList.toggle('is-refilling',!!recharge);
    if(message)status.textContent=message;
    clearTimeout(saveTimer);saveTimer=setTimeout(save,160);
  }
  function tell(message){
    status.textContent=message;tip.textContent=message;tip.hidden=false;
    clearTimeout(tipTimer);tipTimer=setTimeout(()=>{tip.hidden=true;},2200);
  }
  function setActive(next,announce=true){
    active=next;stopDrawing();tracker.reset();setCycles(0);
    document.body.classList.toggle('spray-on',active);
    document.body.classList.toggle('touch-spray',active&&!fine.matches);
    toggle.setAttribute('aria-pressed',String(active));toggle.textContent=active?'Pause spray':'Enable spray';
    open.classList.toggle('paint-active',active);if(fine.matches)store.set('spray',active?'on':'off');
    if(announce)tell(active?(fine.matches?'Spray ready. Drag to paint.':'Spray ready. Pause to scroll.'):'Reading mode.');
  }
  function showPanel(next,focus=true){
    panel.hidden=!next;open.setAttribute('aria-expanded',String(next));
    if(focus)(next?toggle:open).focus({preventScroll:true});
  }
  function setCycles(n){$('shake-count').textContent=`${n}/3`;pad.style.setProperty('--cycles',String(n/3));}
  function inspect(point){
    if(recharge||paint>=99.999)return;
    const result=tracker.move(point.x,point.y,performance.now());setCycles(result.cycles);
    clearTimeout(gestureTimer);gestureTimer=setTimeout(()=>{tracker.reset();setCycles(0);},850);
    if(result.complete)beginRefill('shake');
  }
  function beginRefill(origin){
    if(recharge||paint>=99.999)return;
    stopDrawing();tracker.reset();setCycles(0);
    const before=paint,target=Math.min(100,before+refillAmount()),amount=target-before;
    recharge={before,target,start:performance.now(),duration:motion()?1050:0};
    tell(`${origin==='shake'?'SHAKE!':'Refill'} +${Math.round(amount)}%`);update();
    function tick(now){
      if(!recharge)return;
      const progress=recharge.duration?clamp((now-recharge.start)/recharge.duration,0,1):1;
      paint=recharge.before+(recharge.target-recharge.before)*(1-Math.pow(1-progress,3));
      if(progress>=1){paint=recharge.target;recharge=null;refillFrame=0;update(`Paint charged to ${Math.ceil(paint)}%.`);save();return;}
      update();refillFrame=requestAnimationFrame(tick);
    }
    refillFrame=requestAnimationFrame(tick);
  }
  function makeBrush(key){
    if(brushes.has(key))return brushes.get(key);
    const [a,b]=palette[key], variants=[];
    for(let n=0;n<6;n++){
      const image=document.createElement('canvas');image.width=image.height=144;
      const s=image.getContext('2d');
      for(let layer=0;layer<2;layer++){
        s.fillStyle=layer?b:a;
        for(let i=0;i<130;i++){
          const angle=Math.random()*Math.PI*2,r=Math.sqrt(Math.random())*(layer?44:62);
          s.globalAlpha=(layer?.88:.55)*(1-r/80);
          s.beginPath();s.arc(72+Math.cos(angle)*r,72+Math.sin(angle)*r,.45+Math.random()*(layer?2.3:1.55),0,Math.PI*2);s.fill();
        }
      }
      variants.push(image);
    }
    brushes.set(key,variants);return variants;
  }
  function resize(){
    width=innerWidth;height=innerHeight;const dpr=Math.min(devicePixelRatio||1,1.5);
    wall.width=Math.max(1,Math.round(width*dpr));wall.height=Math.max(1,Math.round(height*dpr));ctx.setTransform(dpr,0,0,dpr,0,0);schedule();
  }
  function schedule(){if(!frame&&!document.hidden)frame=requestAnimationFrame(render);}
  function render(now){
    frame=0;ctx.clearRect(0,0,width,height);
    for(let i=marks.length-1;i>=0;i--){
      const m=marks[i],age=now-m.born;
      if(age>=m.life){marks.splice(i,1);continue;}
      const x=m.x-scrollX,y=m.y-scrollY;
      if(x<-m.size||y<-m.size||x>width+m.size||y>height+m.size)continue;
      const alpha=age<7000?.95:Math.max(0,.95*(1-(age-7000)/(m.life-7000)));
      ctx.globalAlpha=alpha;ctx.drawImage(m.image,x-m.size/2,y-m.size/2,m.size,m.size);
      if(m.drip){ctx.globalAlpha=alpha*.48;ctx.fillStyle=m.color;const length=motion()?Math.min(1,age/1200)*m.drip:m.drip;ctx.fillRect(x+m.offset,y+m.size*.15,1.5,length);}
    }
    ctx.globalAlpha=1;
    if(marks.length&&motion())schedule();
  }
  function mark(x,y){
    if(paint<=0||recharge)return false;
    const brush=nozzles[nozzle],variants=makeBrush(ink),size=brush.size*(.86+Math.random()*.25);
    marks.push({x:x+scrollX,y:y+scrollY,born:performance.now(),life:22000+Math.random()*8000,size,image:variants[Math.floor(Math.random()*variants.length)],drip:Math.random()<.3?8+Math.random()*22:0,offset:(Math.random()-.5)*size*.3,color:palette[ink][0]});
    if(marks.length>420)marks.splice(0,marks.length-420);
    paint=Math.max(0,paint-brush.cost);schedule();return true;
  }
  function stopDrawing(){drawing=null;lastPoint=null;clearInterval(holdTimer);holdTimer=0;}
  function point(e){return {x:e.clientX,y:e.clientY};}
  function excluded(target){return !!target.closest('a,button,input,textarea,select,label,summary,dialog,.site-header, [contenteditable=true]');}
  function start(e){
    if(!active||!e.isPrimary||e.button!==0||excluded(e.target)||document.querySelector('dialog[open]'))return;
    tracker.reset();setCycles(0);
    if(paint<=0){tell('Empty can. Shake three times or open graffiti controls.');return;}
    if(recharge)return;
    drawing=e.pointerId;lastPoint=point(e);mark(lastPoint.x,lastPoint.y);update();
    holdTimer=setInterval(()=>{if(!lastPoint||drawing===null)return;if(mark(lastPoint.x,lastPoint.y))update();else stopDrawing();},85);
  }
  function move(e){
    if(!e.isPrimary||document.querySelector('dialog[open]'))return;
    const p=point(e);
    if(drawing===e.pointerId&&lastPoint){
      if(excluded(e.target)){stopDrawing();return;}
      const dx=p.x-lastPoint.x,dy=p.y-lastPoint.y,d=Math.hypot(dx,dy),spacing=nozzles[nozzle].spacing;
      const count=Math.floor(d/spacing);
      if(count){for(let i=1;i<=count;i++){if(!mark(lastPoint.x+dx*i/count,lastPoint.y+dy*i/count))break;}lastPoint=p;update();if(paint<=0)stopDrawing();}
      return;
    }
    if(active&&e.pointerType!=='touch'&&!excluded(e.target)&&!(e.buttons&1))inspect(p);
  }
  open.addEventListener('click',()=>showPanel(panel.hidden));
  $('paint-close').addEventListener('click',()=>showPanel(false));
  $('open-studio')?.addEventListener('click',()=>{showPanel(true);});
  toggle.addEventListener('click',()=>setActive(!active));refill.addEventListener('click',()=>beginRefill('button'));
  $('clear-wall').addEventListener('click',()=>{marks.length=0;ctx.clearRect(0,0,width,height);tell('Wall cleared.');});
  stampButton.addEventListener('click',()=>{const left=width<600?width*.08:width*.04;const y=height*(.26+(keyboardIndex++%5)*.13);for(let i=0;i<5;i++)mark(left+i*3,y+i*2);update('Ink stamped on the background.');});
  function syncChoices(){panel.querySelectorAll('[data-ink]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.ink===ink)));$('brush-size').value=nozzle;}
  panel.querySelectorAll('[data-ink]').forEach(button=>button.addEventListener('click',()=>{ink=button.dataset.ink;store.set('ink',ink);syncChoices();}));
  $('brush-size').addEventListener('change',e=>{nozzle=e.target.value;store.set('nozzle',nozzle);});
  pad.addEventListener('pointerdown',e=>{if(e.button!==0||!e.isPrimary)return;shakePointer=e.pointerId;shakeDragged=false;tracker.reset();setCycles(0);inspect(point(e));pad.setPointerCapture(e.pointerId);});
  pad.addEventListener('pointermove',e=>{if(shakePointer!==e.pointerId)return;if(Math.abs(e.movementX)+Math.abs(e.movementY)>2)shakeDragged=true;inspect(point(e));});
  for(const name of ['pointerup','pointercancel','lostpointercapture'])pad.addEventListener(name,()=>{shakePointer=null;});
  pad.addEventListener('click',e=>{if(!shakeDragged||e.detail===0)beginRefill('button');shakeDragged=false;});
  document.addEventListener('pointerdown',e=>{if(!panel.hidden&&!panel.contains(e.target)&&!open.contains(e.target)&&!e.target.closest('#open-studio'))showPanel(false,false);start(e);});
  document.addEventListener('pointermove',move,{passive:true});
  for(const name of ['pointerup','pointercancel','blur'])window.addEventListener(name,stopDrawing);
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'&&!panel.hidden){showPanel(false);return;}
    if(e.key.toLowerCase()==='p'&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&!e.repeat&&!e.target.closest('input,textarea,select,[contenteditable=true]')&&!document.querySelector('dialog[open]')){e.preventDefault();setActive(!active);}
  });
  addEventListener('resize',resize,{passive:true});addEventListener('scroll',schedule,{passive:true});
  addEventListener('pagehide',()=>{stopDrawing();if(recharge)paint=recharge.target;save();});
  document.addEventListener('visibilitychange',()=>{if(document.hidden){stopDrawing();if(frame)cancelAnimationFrame(frame);frame=0;}else schedule();});
  fine.addEventListener('change',()=>setActive(false,false));
  new MutationObserver(schedule).observe(document.documentElement,{attributes:true,attributeFilter:['data-motion']});
  if(!fine.matches)$('touch-hint').textContent='Enable spray to draw with a finger. Pause spray to scroll.';
  open.closest('.paint-tools').hidden=false;const promo=$('open-studio');if(promo)promo.hidden=false;
  syncChoices();setActive(active,false);update();resize();
})();
