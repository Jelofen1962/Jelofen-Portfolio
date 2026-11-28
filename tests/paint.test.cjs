const {test}=require('node:test');const assert=require('node:assert/strict');
const {readPaint,refillAmount,ShakeTracker}=require('../assets/paint-core.js');
test('zero stays empty; invalid values recover; range clamps',()=>{assert.equal(readPaint('0'),0);assert.equal(readPaint('NaN'),100);assert.equal(readPaint(''),100);assert.equal(readPaint('120'),100);assert.equal(readPaint('-5'),0);});
test('refill is exactly 23–26 percentage points',()=>{assert.deepEqual([0,.25,.5,.75,.99999].map(x=>refillAmount(()=>x)),[23,24,25,26,26]);});
for(const axis of ['x','y'])test(`${axis}: three complete shakes, not two`,()=>{const t=new ShakeTracker();let now=0;let result=t.move(0,0,now);for(let i=0;i<6;i++){let p=i%2===0?90:0;result=t.move(axis==='x'?p:0,axis==='y'?p:0,now+=100);assert.equal(result.complete,i===5);assert.equal(result.cycles,Math.floor((i+1)/2));}});
test('small steps accumulate, diagonal and idle break gestures',()=>{const t=new ShakeTracker();let n=0;t.move(0,0,n);for(let i=1;i<=5;i++)t.move(i*10,0,n+=10);assert.equal(t.legs,1);t.move(0,0,n+=30);assert.equal(t.legs,2);t.move(80,80,n+=30);assert.equal(t.legs,0);t.move(80,0,n+=1000);assert.equal(t.legs,0);});
test('ordinary one-direction movement does not refill',()=>{const t=new ShakeTracker();let r;for(let i=0;i<20;i++)r=t.move(i*50,0,i*20);assert.equal(r.complete,false);assert.equal(r.cycles,0);});
