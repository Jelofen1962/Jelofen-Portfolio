/* Pure gesture and paint mechanics; also used by the Node regression tests. */
(function(root){
  'use strict';
  const clamp = (value,min,max) => Math.min(max,Math.max(min,value));
  function readPaint(raw){ const value=Number(raw); return raw===null||raw===''||!Number.isFinite(value)?100:clamp(value,0,100); }
  function refillAmount(random=Math.random){ return 23+Math.floor(clamp(random(),0,.999999)*4); }
  class ShakeTracker {
    constructor({distance=42,timeout=800}={}){this.distance=distance;this.timeout=timeout;this.reset();}
    reset(){this.anchor=null;this.axis=null;this.direction=0;this.legs=0;this.last=0;}
    move(x,y,now){
      if(!this.anchor||now-this.last>this.timeout){this.reset();this.anchor={x,y};this.last=now;return {cycles:0,complete:false};}
      this.last=now;
      const dx=x-this.anchor.x,dy=y-this.anchor.y;
      const axis=Math.abs(dx)>=Math.abs(dy)?'x':'y';
      const major=axis==='x'?dx:dy,minor=axis==='x'?dy:dx;
      if(Math.abs(major)<this.distance)return {cycles:Math.floor(this.legs/2),complete:false};
      this.anchor={x,y};
      if(Math.abs(major)<Math.abs(minor)*1.25){this.axis=null;this.direction=0;this.legs=0;return {cycles:0,complete:false};}
      const direction=Math.sign(major);
      if(axis!==this.axis){this.axis=axis;this.direction=0;this.legs=0;}
      if(direction!==this.direction){this.direction=direction;this.legs++;}
      if(this.legs===6){this.reset();this.anchor={x,y};this.last=now;return {cycles:3,complete:true};}
      return {cycles:Math.floor(this.legs/2),complete:false};
    }
  }
  const api=Object.freeze({clamp,readPaint,refillAmount,ShakeTracker});
  if(typeof module==='object'&&module.exports)module.exports=api;else root.JeloPaintCore=api;
})(typeof window==='undefined'?globalThis:window);
