/* HeyMoon chat box: a plain port of the landing's Field (heymoon-landing, src/site/shell/Field.tsx and lib/field.ts).
   One box for everybody: a store link, a handle, or plain words. Same rules, same timings. */
(function(){
var F=[].slice.call(document.querySelectorAll("[data-hm-chat-start]"));if(!F.length)return;
var still=matchMedia("(prefers-reduced-motion: reduce)").matches,MARKS=["store","handle","words"];
var DOMAIN=/^(https?:\/\/)?([a-z0-9-]+\.)+[a-z]{2,}(\/\S*)?$/i,SOCIAL=/(^|\.)(instagram|tiktok|snapchat|youtube)\.com$/;
var SAYS=/\b(i'?m|i am|im|as)\s+(an?\s+)?(content\s+|ugc\s+)?(creator|influencer|tiktoker|youtuber|blogger|vlogger)\b|\bjoin\s+as\s+(an?\s+)?(content\s+)?(creator|influencer)\b|(أنا|انا)\s+(صانع|صانعة|مؤثر|مؤثرة|انفلونسر|إنفلونسر|بلوقر|بلوجر)/i;
function norm(r){return r.trim().toLowerCase().replace(/^https?:\/\//,"").replace(/^www\./,"").replace(/\/.*$/,"")}
function key(r){var s=r.trim().toLowerCase().replace(/[?#].*$/,"").replace(/^[a-z]+:\/\//,"").replace(/^[^/\s]+\.[a-z]{2,}\//,"");
 return (s.split("/").filter(Boolean).pop()||"").replace(/^@/,"").replace(/\s+/g,"")}
function handle(r){var k=key(r);return /^[a-z0-9._]{1,30}$/.test(k)&&!/^([a-z0-9-]+\.)?(instagram|tiktok)\.com$/.test(k)?"@"+k:null}
function read(raw){var t=raw.trim(),h,u;if(!t)return null;
 if(!/\s/.test(t)){
  if(t[0]==="@"&&(h=handle(t)))return{kind:"handle",value:h};
  if(DOMAIN.test(t)){u=norm(t);if(!SOCIAL.test(u))return{kind:"store",value:u};
   h=handle(t);return h?{kind:"handle",value:h}:{kind:"words",value:t}}}
 return{kind:SAYS.test(t)?"creator":"words",value:t}}
F.forEach(function(f){
 var box=f.querySelector(".cb"),ta=f.querySelector("textarea"),bt=f.querySelector(".cb-send"),ht=f.querySelector("[data-hint]"),
  msg=f.querySelector(".cb-msg"),ic=f.querySelectorAll(".cb-ic [data-m]"),c=JSON.parse(f.dataset.copy),rtl=document.documentElement.dir==="rtl",
  H=c.hints,i=0,shown=H[0],timer,errT,on=false;
 function mark(m){ic.forEach(function(x){x.dataset.on=String(x.dataset.m===m)})}
 function say(t,bad){clearTimeout(errT);msg.textContent=t||"";f.dataset.message=String(!!t);f.dataset.invalid=String(!!bad);ta.setAttribute("aria-invalid",String(!!bad))}
 function sync(){var e=read(ta.value);bt.disabled=!e;
  mark(e?(e.kind==="store"||e.kind==="words"?e.kind:"handle"):MARKS[i]);
  ta.dir=rtl?"rtl":e&&(e.kind==="words"||e.kind==="creator")?"auto":"ltr";
  ta.style.unicodeBidi=rtl&&ta.value?"plaintext":""}
 /* the examples: typed at 85 ms a letter, held 2.2 s, deleted at 35 ms; only while on screen */
 function write(t){shown=t;ht.textContent=t}
 function type(n){write(H[i].slice(0,n));timer=setTimeout(function(){n<H[i].length?type(n+1):del()},n<H[i].length?85:2200)}
 function del(){if(!shown.length){timer=setTimeout(function(){type(1)},85);return}
  write(shown.slice(0,-1));if(!shown.length){i=(i+1)%H.length;if(!ta.value.trim())mark(MARKS[i])}timer=setTimeout(del,35)}
 if(!still&&"IntersectionObserver"in window)new IntersectionObserver(function(es){var v=es[es.length-1].isIntersecting;if(v===on)return;on=v;
  clearTimeout(timer);
  if(v)timer=setTimeout(del,2200);else write(H[i])}).observe(box);
 ta.addEventListener("input",function(){say("");sync()});
 ta.addEventListener("keydown",function(e){if(e.key!=="Enter"||e.shiftKey||e.isComposing)return;e.preventDefault();
  /* through submit, not the button: an empty box answers with its line */
  f.requestSubmit?f.requestSubmit():bt.click()});
 f.addEventListener("submit",function(e){var r=read(ta.value);
  if(!r){e.preventDefault();say(c.invalid,true);ta.focus();errT=setTimeout(function(){say("")},4000);return}
  /* the hook for the real chat: listen for hm:chat-start and call preventDefault() to take over */
  var ev=new CustomEvent("hm:chat-start",{bubbles:true,cancelable:true,detail:{kind:r.kind,value:r.value,raw:ta.value,position:f.dataset.position,page_path:location.pathname}});
  if(!f.dispatchEvent(ev)){e.preventDefault();return}
  if(r.kind==="handle"||r.kind==="creator"){e.preventDefault();say(c.soon)}});
 f.querySelectorAll(".cb-try button").forEach(function(b){b.addEventListener("click",function(){ta.value=b.textContent;say("");sync();ta.focus()})});
 sync();
});
})();
