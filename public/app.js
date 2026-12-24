{
const D={"cols":12,"rows":14,"pools":[[[0,1,0],[2,2,1],[3,4,0],[5,6,0],[2,7,0],[8,8,1],[9,9,1],[10,11,0],[12,12,1],[13,13,1],[14,14,1],[15,15,1],[16,17,0],[18,18,1],[19,20,0],[21,22,0],[23,24,0],[25,25,1],[26,26,1],[27,27,1],[28,29,0],[30,30,1],[31,32,0],[33,34,0],[35,35,1],[36,36,1],[37,38,0],[39,40,0],[41,42,0],[43,43,1],[44,45,0],[46,47,0],[48,48,1],[49,50,0],[51,51,1],[52,52,1],[53,53,1],[54,54,1],[55,55,1],[56,57,0],[58,58,1]],[[31,31,1],[59,59,1],[60,61,0],[62,63,0],[16,64,0],[65,65,1],[66,66,1],[67,67,1],[68,68,1],[69,69,1],[19,70,0],[71,72,0],[73,74,0],[75,75,1],[39,39,1],[76,76,1],[77,77,1],[78,79,0],[80,81,0],[82,82,1],[83,83,1],[84,85,0],[86,87,0],[88,89,0],[90,91,0],[92,93,0],[76,13,0],[52,30,0],[41,41,1],[94,94,1],[95,95,1],[96,96,1],[97,98,0],[99,100,0],[101,102,0],[103,104,0],[67,53,0],[47,105,0],[106,106,1],[46,107,0],[12,87,0]],[[108,109,0],[110,111,0],[112,112,1],[113,55,0],[114,82,0],[115,116,0],[117,117,1],[118,119,0],[120,121,0],[122,123,0],[124,125,0],[93,126,0],[127,128,0],[129,130,0],[131,132,0],[133,134,0],[23,23,1],[75,135,0],[126,107,0],[36,48,0],[136,131,0],[137,138,0],[139,140,0],[141,142,0],[100,100,1],[143,144,0],[40,40,1],[145,146,0],[147,148,0],[149,149,1],[150,92,0],[151,152,0],[153,154,0],[155,156,0],[157,158,0],[147,156,0],[120,159,0],[160,160,1],[161,161,1],[162,162,1],[107,163,0]]]}, DAY1=/*DAY1*/'2026-12-24', SITE='quickadoo.com';
const ROUNDS=[[5,6],[7,8],[8,10]], LIMIT=30, PEN=2;
// panel colour and accent change every day (same idea as the shorts)
const PAL=[['#5a0a3c','#ffe150'],['#280a6e','#ffe65a'],['#04285a','#ffeb64'],['#320850','#82f0ff'],['#500a32','#fff078'],['#6e2800','#ffffff'],['#0a3c1e','#ffeb5a'],['#190a64','#78ffd2']];
const $=id=>document.getElementById(id), KEY='quickadoo.v1';
let mem={points:0,streak:0,best:0,last:0,day:null};
try{Object.assign(mem,JSON.parse(localStorage.getItem(KEY))||{})}catch(e){}
const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(mem))}catch(e){}};

/* anonymous daily counter: sends one word and the puzzle number, never an id. At most once per word, device and day. */
const count1=e=>{if(mem.nocount||navigator.globalPrivacyControl)return;const n=today();if(!mem.z||mem.z.n!==n)mem.z={n,s:[]};if(mem.z.s.includes(e))return;mem.z.s.push(e);save();try{fetch('/api/count',{method:'POST',body:e+':'+n,keepalive:true}).catch(()=>{})}catch(x){}};

const midnight=(d=new Date())=>Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/864e5;
const today=()=>Math.max(1,midnight()-midnight(new Date(DAY1+'T12:00'))+1);
const rng=s=>()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const daily=n=>ROUNDS.map(([c,r],i)=>{const p=D.pools[i],q=rng(n*7919+i*104729);q();return{c,r,pair:p[(n-1)%p.length],odd:Math.floor(q()*c*r)}});
const practice=()=>{const n=today();return ROUNDS.map(([c,r],i)=>{const p=D.pools[i];let k;do k=Math.floor(Math.random()*p.length);while((k-(n-1)%p.length+p.length)%p.length<7);return{c,r,pair:p[k],odd:Math.floor(Math.random()*c*r)}})};

const pic=(k,f)=>`<i class="${f?'f':''}" style="background-position:${k%D.cols/(D.cols-1)*100}% ${Math.floor(k/D.cols)/(D.rows-1)*100}%"></i>`;
const board=(b,tag='button')=>{let h='';for(let i=0;i<b.c*b.r;i++){const o=i===b.odd;h+=`<${tag} ${tag==='button'?`type="button" aria-label="Row ${Math.floor(i/b.c)+1}, column ${i%b.c+1}"`:''} class="tile" data-i="${i}" style="--i:${i%b.c+Math.floor(i/b.c)}">${pic(o?b.pair[1]:b.pair[0],o&&b.pair[2])}</${tag}>`}return h};
const fmt=n=>n.toLocaleString('en-US');
const pts=r=>r.ok?Math.round(Math.min(1000,Math.max(100,1000-(r.t-2)*35))/10)*10:0;
const mark=r=>!r.ok?'🔴':r.t<5?'🟢':r.t<12?'🟡':'🟠';
document.documentElement.style.setProperty('--rows',D.rows*100+'%');

function wallet(){
  const n=today(),alive=mem.last>=n-1?mem.streak:0,parts=[];
  if(mem.points)parts.push(fmt(mem.points)+' points');
  if(alive)parts.push(alive+'-day streak');
  $('wallet').innerHTML=parts.join('<br>');
  const s=mem.day&&mem.day.n===n?mem.day:null;
  $('cta').textContent=s&&s.res.length===3?'See today’s result':s&&(s.res.length||s.start)?'Continue today’s puzzle':'Play today’s puzzle';
}

/* ---- game ---- */
let G=null,raf=0,wait=0;
function setPal(n){const p=PAL[(n*3)%PAL.length];$('panel').style.setProperty('--deep',p[0]);$('panel').style.setProperty('--acc',p[1])}
function stop(){cancelAnimationFrame(raf);clearTimeout(wait)}
function open(){
  stop();const n=today();
  if(!mem.day||mem.day.n!==n)mem.day={n,res:[],start:0,wrong:0};
  G={free:false,n,boards:daily(n),s:mem.day};setPal(n);
  if(G.s.res.length===3)return result();
  if(G.s.start)return round();
  intro();
}
function free(){count1('practice');stop();G={free:true,n:today(),boards:practice(),s:{res:[],start:0,wrong:0}};setPal(Math.floor(Math.random()*8));round()}
function head(t,i){$('label').textContent=t;$('dots').innerHTML=[0,1,2].map(k=>`<i class="${k<i?'on':''}"></i>`).join('')}
function clock(t){const l=Math.max(0,1-t/LIMIT);$('bar').style.transform=`scaleX(${l})`;$('time').textContent=t.toFixed(1)}
function intro(){
  const k=G.s.res.length;head('Puzzle '+G.n,k);clock(0);
  $('stage').className='stage';
  $('stage').innerHTML=`<div class="card"><h2>${k?'Ready for board '+(k+1)+'?':'Three boards. One odd emoji on each.'}</h2><p>Tap the one that doesn’t belong. The faster you are, the more points you get. A wrong tap costs ${PEN} seconds, and after ${LIMIT} seconds the board is over.</p><button class="btn" type="button" id="go">${k?'Continue':'Start the clock'}</button></div>`;
  $('go').onclick=round;
}
function round(){
  const i=G.s.res.length,b=G.boards[i];
  if(!G.s.start){G.s.start=Date.now();G.s.wrong=0;if(!G.free){save();count1('start')}}
  head(G.free?'Practice':'Puzzle '+G.n,i+1);
  const st=$('stage');st.className='stage in';
  st.innerHTML=`<div class="grid" style="--c:${b.c};--g:${[8,5,4][i]}px">${board(b)}</div>`;
  st.onclick=e=>{const t=e.target.closest('.tile');if(!t||st.classList.contains('done')||!st.contains(t))return;
    if(+t.dataset.i===b.odd)end(true);else{G.s.wrong++;if(!G.free)save();t.classList.remove('no');void t.offsetWidth;t.classList.add('no');$('live').textContent='Not that one'}};
  st.onkeydown=e=>{const t=e.target.closest('.tile'),d={ArrowLeft:-1,ArrowRight:1,ArrowUp:-b.c,ArrowDown:b.c}[e.key];if(t&&d){e.preventDefault();const q=st.querySelectorAll('.tile')[+t.dataset.i+d];if(q)q.focus()}};
  tick();
}
const spent=()=>Math.max(0,(Date.now()-G.s.start)/1000)+G.s.wrong*PEN;
function tick(){const t=spent();if(t>=LIMIT){clock(LIMIT);return end(false)}clock(t);raf=requestAnimationFrame(tick)}
function end(ok){
  stop();const i=G.s.res.length,b=G.boards[i],t=Math.min(LIMIT,spent()),r={ok:ok&&t<LIMIT,t:Math.round(t*10)/10,w:G.s.wrong};
  G.s.res.push(r);G.s.start=0;clock(r.t);
  if(!G.free){mem.points+=pts(r);if(G.s.res.length===3){mem.streak=mem.last===G.n-1?mem.streak+1:1;mem.last=G.n;mem.best=Math.max(mem.best,G.s.res.reduce((a,x)=>a+pts(x),0))}save();wallet();if(G.s.res.length===3)count1('finish')}
  const st=$('stage');st.classList.remove('in');st.classList.add('done');st.querySelectorAll('.tile')[b.odd].classList.add('hit');
  const say=r.ok?`Got it! +${fmt(pts(r))}`:'Time’s up. Here it is.';
  $('label').innerHTML=`<b class="toast">${say}</b>`;$('live').textContent=say;look(0,-1);
  const g=G;wait=setTimeout(()=>{if(G===g)G.s.res.length===3?result():round()},1500);
}
function result(){
  const R=G.s.res,sum=R.reduce((a,r)=>a+pts(r),0),found=R.filter(r=>r.ok).length,g=G;
  head(G.free?'Practice':'Puzzle '+G.n,3);clock(Math.min(LIMIT*3,R.reduce((a,r)=>a+r.t,0)));$('bar').style.transform='scaleX(0)';
  const st=$('stage');st.className='stage';st.onclick=st.onkeydown=null;
  st.innerHTML=`<div class="card"><p class="score">${fmt(sum)}</p><p>points of 3,000. You found ${found} of 3.</p>
  <ul class="res">${R.map((r,i)=>{const p=G.boards[i].pair;return`<li><span class="tile">${pic(p[0])}</span><span class="tile">${pic(p[1],p[2])}</span><span>${r.ok?r.t.toFixed(1)+' s':'Not found'}${r.w?`, ${r.w} wrong`:''}</span><em>${fmt(pts(r))}</em></li>`}).join('')}</ul>
  ${G.free?'<button class="btn" type="button" id="again">Another round</button>':`<button class="btn" type="button" id="share">Share my result</button><button class="btn quiet" type="button" id="again">Practice with random boards</button><p style="margin:16px 0 0" id="next"></p>`}</div>`;
  $('again').onclick=free;
  if(!G.free){
    $('share').onclick=async()=>{count1('share');const txt=`Quickadoo ${g.n} 👀 ${fmt(sum)} points\n${R.map(mark).join('')}\n${SITE}`,b=$('share');
      try{if(navigator.share&&matchMedia('(pointer:coarse)').matches){await navigator.share({text:txt});return}}catch(e){if(e.name==='AbortError')return}
      try{await navigator.clipboard.writeText(txt);b.textContent='Copied'}catch(e){const a=document.createElement('textarea');a.value=txt;document.body.append(a);a.select();const ok=document.execCommand('copy');a.remove();b.textContent=ok?'Copied':'Could not copy'}
      setTimeout(()=>{b.textContent='Share my result'},1800)};
    const count=()=>{if(G!==g||!$('next'))return;if(today()!==g.n)return open();const d=new Date(),m=new Date(d.getFullYear(),d.getMonth(),d.getDate()+1)-d,h=Math.floor(m/36e5),k=Math.floor(m%36e5/6e4);$('next').textContent=`Next puzzle in ${h} h ${k} min`;wait=setTimeout(count,15e3)};count();
  }
}

/* ---- home ---- */
const pick=(c,r)=>{const p=D.pools[0];return{c,r,pair:p[Math.floor(Math.random()*p.length)],odd:Math.floor(Math.random()*c*r)}};
function demo(){const b=pick(4,4),g=$('demoGrid');g.style.setProperty('--c',4);g.className='grid';g.innerHTML=board(b);
  g.onclick=e=>{const t=e.target.closest('.tile');if(!t||g.classList.contains('done'))return;
    if(+t.dataset.i===b.odd){g.classList.add('done');t.classList.add('hit');$('demoSay').textContent='Quick! Here’s another';setTimeout(demo,1300)}
    else{t.classList.remove('no');void t.offsetWidth;t.classList.add('no');$('demoSay').textContent='Not that one'}}}
const SH=[['4mnyR9vJ9OA','Only sharp eyes find all 3'],['cLstykcXj8Y','80 emojis, 1 is different'],['QtZi-KBOH-4','1 emoji is not like the others']];
$('shorts').innerHTML=SH.map(([id,t],i)=>`<a class="short" href="https://www.youtube.com/shorts/${id}" target="_blank" rel="noopener" style="background:${['#8a1f5c','#1f4fb0','#0b7a68'][i]}"><span>${t}</span><span class="grid" style="--c:4" aria-hidden="true">${board({c:4,r:4,pair:D.pools[0][i*5+2],odd:[6,9,3][i]},'span')}</span><b>Watch on YouTube</b></a>`).join('');
$('chan').innerHTML=[['Pick A Marble','UCWFNeaf9KJQKWXFCoTtKoUw','Pick one, then hope','#FFD9E4'],['Track The Ball','UCnASDc5J1RAtXm_bVn5JZrQ','Which cup hides it?','#D6E8FF'],['The Bounce Lab','UCf9U-91tHvuGcuOvBdMDkHg','Will it get out?','#E5DBFF'],['Pick A Country','UC-P1e71G0tnRkaqv-8cliiQ','Last flag in the ring wins','#D3F3E6'],['Pick A Kingdom','UCHBmPuuYY5K4daP9Dsnub3Q','Who rules in the end?','#FFE9B0'],['Pixel Cut','UCkRwXIqoZJzXLHqkUIxhw0w','Guess it before it’s sharp','#FFDCC7']].map(([n,id,s,c])=>`<li><a style="background:${c}" href="https://www.youtube.com/channel/${id}" target="_blank" rel="noopener">${n}<span>${s}</span></a></li>`).join('');

/* logo eyes follow the pointer */
const pup=document.querySelector('.pup');
function look(x,y){pup.style.transform=`translate(${x*14}px,${y*10}px)`}
look(1,-1);
addEventListener('pointermove',e=>{const r=pup.closest('svg').getBoundingClientRect(),x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2,l=Math.hypot(x,y)||1;look(x/l,y/l)},{passive:true});

let armed=0;$('wipe').onclick=()=>{const b=$('wipe');if(!armed){armed=1;b.textContent='Tap again to delete everything';setTimeout(()=>{if(armed){armed=0;b.textContent='Delete my saved game data'}},4000);return}
  armed=0;const nc=mem.nocount;mem={points:0,streak:0,best:0,last:0,day:null};try{localStorage.removeItem(KEY)}catch(e){}if(nc){mem.nocount=1;save()}b.textContent='Deleted';wallet()};

const nc=()=>{$('nocount').textContent=mem.nocount?'Not counted on this device. Count me again':'Don’t count me on this device'};
$('nocount').onclick=()=>{mem.nocount=mem.nocount?0:1;save();nc()};nc();

function route(){const v=['play','privacy'].includes(location.hash.slice(1))?location.hash.slice(1):'home';
  stop();G=null;for(const x of ['home','play','privacy'])$(x).hidden=x!==v;document.body.style.setProperty('--v',v);
  scrollTo(0,0);wallet();if(v==='play')open();if(v==='home'){$('demoSay').textContent='Warm up: find the odd one';demo()}}
addEventListener('hashchange',route);document.addEventListener('visibilitychange',()=>{if(!document.hidden){wallet();if(G&&!G.free&&G.n!==today()&&!G.s.start)open()}});
route();
count1('open');if(mem.last&&mem.last<today()){count1('back');if(mem.last===today()-1)count1('back1')}
}
