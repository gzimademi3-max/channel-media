// Anonymous daily counter. Sends one word and the puzzle number, never an id. At most once per word, device and day.
{
const K='quickadoo.count',$=id=>document.getElementById(id),day=(d=new Date())=>Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/864e5;
const today=()=>Math.max(1,day()-day(new Date('2026-12-24T12:00'))+1),read=k=>{try{return JSON.parse(localStorage.getItem(k))||{}}catch(e){return{}}};
let m=read(K);const save=()=>{try{localStorage.setItem(K,JSON.stringify(m))}catch(e){}};
const has=e=>m.n===today()&&m.s.includes(e);
const count=e=>{if(m.off||navigator.globalPrivacyControl||has(e))return;const n=today();if(m.n!==n){m.n=n;m.s=[]}m.s.push(e);save();try{fetch('/api/count',{method:'POST',body:e+':'+n,keepalive:true}).catch(()=>{})}catch(x){}};
const last=read('quickadoo.v1').last;count('open');
if(last&&last<today()){count('back');if(last===today()-1)count('back1')}
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
  if(b.id==='go')count('start');if(b.id==='share')count('share');if(b.id==='again')count('practice');
  if(b.id==='nocount'){m.off=m.off?0:1;save();label()}
  if(b.id==='wipe'&&b.textContent==='Deleted'&&!m.off){m={};try{localStorage.removeItem(K)}catch(x){}}});
new MutationObserver(()=>{if($('share')&&has('start'))count('finish')}).observe($('stage'),{childList:true});
const label=()=>{$('nocount').textContent=m.off?'Not counted on this device. Count me again':'Don’t count me on this device'};label();
}
