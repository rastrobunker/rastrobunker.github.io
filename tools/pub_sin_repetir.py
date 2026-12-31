"""Pone en las páginas 'publicar fácil' el control para no publicar dos veces la misma pieza en la misma cuenta.
La página lee la tabla `publicaciones` (Supabase) antes de cada pieza, salta las ya publicadas a mano o por Chrome,
y aparta 15 min la pieza que está abierta (rb_apartar) para que otra persona o el automático no tome la misma.
Uso: python3 tools/pub_sin_repetir.py [archivos]   (sin archivos: plantilla y todas las de pub/)"""
import glob,os,sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
JS=r'''/*SIN-REPETIR v1*/
const RB_S='https://pumdulcvvnxsdagnysur.supabase.co/rest/v1/',RB_K='sb_publishable_BZC6dGtbhKOhzHoWEUgphw_S0e_H8Gm',RB_V=(document.title.split(' · ')[1]||'?').slice(0,40);
let REFS=null,ULT=0,LEYO=false,TURNO=0;const PR=new Set(),PC=new Set(),OCU=new Set(),FORZ=new Set();
const RB_SES=(()=>{let d='';try{d=sessionStorage.getItem('rb-ses');if(!d){d=Math.random().toString(36).slice(2,8);sessionStorage.setItem('rb-ses',d)}}catch(e){d=Math.random().toString(36).slice(2,8)}return (RB_DEV()+'-'+d).slice(0,30)})();
const conTope=(p,ms)=>Promise.race([p,new Promise((_,no)=>setTimeout(()=>no(new Error('tiempo')),ms))]);
const yaPub=x=>!FORZ.has(x.r)&&(S.hechas.includes(x.r)||PR.has(x.r)||(!x.k&&PC.has(x.c)));
const nPub=()=>D.filter(x=>yaPub(x)||S.hechas.includes(x.r)).length;
/* un código se puede reusar: el código de cada publicación sale de su referencia (refs.json) */
async function leePub(){if(!REFS)REFS=await fetch('../refs.json').then(r=>r.ok?r.json():{}).catch(()=>({}));
for(;;){const r=await fetch(RB_S+'publicaciones?select=id,ref,codigo&vendedor=eq.'+encodeURIComponent(RB_V)+'&id=gt.'+ULT+'&order=id.asc&limit=1000',{headers:{apikey:RB_K},cache:'no-store'});if(!r.ok)throw new Error('HTTP '+r.status);const f=await r.json();for(const q of f){ULT=Math.max(ULT,q.id);if(q.ref)PR.add(q.ref);PC.add(REFS[q.ref]||q.codigo)}if(f.length<1000)break}LEYO=true;
for(const x of D)if((S.sin||[]).includes(x.r)){if(!PR.has(x.r))RB_REG(x);S.sin=S.sin.filter(r=>r!==x.r);sv()}}
async function apartar(x){try{const r=await conTope(fetch(RB_S+'rpc/rb_apartar',{method:'POST',headers:{apikey:RB_K,'Content-Type':'application/json'},body:JSON.stringify({v:RB_V,c:x.r,r:x.r,d:RB_SES})}),6000);return r.ok?await r.json():'libre'}catch(e){return 'libre'}}
/* paso 1: hacia adelante saltando las ya publicadas · paso 0: esa misma */
async function ir(j,paso){const n=++TURNO;let mal=false;try{await conTope(leePub(),LEYO?6000:12000)}catch(e){mal=true}if(n!==TURNO)return;S.i=Math.max(0,j);let est='libre';
for(;;){if(paso)while(S.i<D.length&&yaPub(D[S.i]))S.i++;const x=D[S.i];if(!x||yaPub(x))break;if(FORZ.has(x.r))break;est=await apartar(x);if(n!==TURNO)return;if(est==='publicada'){PR.add(x.r);if(!paso)break;continue}if(est==='ocupada'&&paso){OCU.add(x.r);S.i++;est='libre';continue}break}
sv();ver(est);if(mal)ay.textContent='⚠️ Sin conexión: no pude revisar lo que ya está publicado. Revisa el internet antes de publicar.';scrollTo(0,0)}
function tarjetaYa(x,ocupada){v.innerHTML=`<div class="card"><div class="ref">Pieza ${S.i+1} de ${D.length} · Código ${x.c}</div><div class="tt">${x.t.replace(/</g,'&lt;')}</div><div class="mp" style="border:2px solid var(--grn);color:var(--ink);font-weight:700">${ocupada?'⏳ Otra persona tiene abierta esta pieza ahora mismo. No la publiques: sigue con la próxima.':'✅ Esta ya está publicada en esta cuenta. No la publiques otra vez.'}</div><button class="listo" id="sg">Siguiente →</button><div class="nav"><button id="at">← Anterior</button><button id="fz">La borré de Marketplace: publicarla de nuevo</button></div></div>`;
document.getElementById('sg').onclick=()=>ir(S.i+1,1);document.getElementById('at').onclick=()=>ir(S.i-1,0);const f=document.getElementById('fz');if(ocupada)f.remove();else f.onclick=()=>{FORZ.add(x.r);ver()}}
'''
R=[("let S={i:0,hechas:[]};",JS+"let S={i:0,hechas:[]};"),
("function ver(){cuenta();ay.textContent='';if(S.i>=D.length)return final();const x=D[S.i],ya=S.hechas.includes(x.r);",
 "function ver(est){cuenta();ay.textContent='';if(S.i>=D.length)return final();const x=D[S.i],ya=false;if(yaPub(x))return tarjetaYa(x);if(est==='ocupada')return tarjetaYa(x,true);"),
("v.querySelector('.listo').onclick=()=>{if(!S.hechas.includes(x.r)){S.hechas.push(x.r);RB_REG(x)}S.i++;sv();ver();scrollTo(0,0)};",
 "v.querySelector('.listo').onclick=()=>{if(!S.hechas.includes(x.r))S.hechas.push(x.r);FORZ.delete(x.r);PR.add(x.r);RB_REG(x);sv();ir(S.i+1,1)};"),
("document.getElementById('ir1').onclick=()=>{S.i=0;sv();ver();scrollTo(0,0)};","document.getElementById('ir1').onclick=()=>ir(0,1);"),
("document.getElementById('ir').onchange=e=>{S.i=+e.target.value;sv();ver();scrollTo(0,0)};","document.getElementById('ir').onchange=e=>ir(+e.target.value,0);"),
("document.getElementById('at').onclick=()=>{if(S.i>0){S.i--;sv();ver();scrollTo(0,0)}};","document.getElementById('at').onclick=()=>ir(S.i-1,0);"),
("document.getElementById('sa').onclick=()=>{S.i++;sv();ver();scrollTo(0,0)}}","document.getElementById('sa').onclick=()=>ir(S.i+1,1)}"),
("document.getElementById('rv').onclick=()=>{S.i=0;sv();ver()}}","document.getElementById('rv').onclick=()=>ir(0,0);const fa=D.findIndex(x=>!yaPub(x));if(fa>=0){const b=document.createElement('button');b.className='listo';b.textContent='Ver las '+D.filter(x=>!yaPub(x)).length+' que faltan';b.onclick=()=>ir(fa,0);document.getElementById('av').after(b)}}"),
("v.querySelectorAll('.paso').forEach(b=>b.onclick=async()=>{const k=b.dataset.k;","v.querySelectorAll('.paso').forEach(b=>b.onclick=async()=>{const k=b.dataset.k;apartar(x).then(e=>{if(e==='publicada'&&D[S.i]===x&&!FORZ.has(x.r)&&!yaPub(x)){PR.add(x.r);ver()}});"),
(".catch(()=>{})}catch(e){}}",".then(r=>{if(!r.ok&&r.status!==409)throw 0}).catch(()=>{S.sin=[...new Set([...(S.sin||[]),x.r])];sv()})}catch(e){}}"),
("\nver();\n</script>","\nv.innerHTML='<div class=\"card\"><div class=\"tt\">Revisando lo que ya está publicado…</div></div>';ir(S.i,1);\n</script>")]
fs=sys.argv[1:] or ['tools/pack_plantilla.html']+sorted(glob.glob('pub/*.html'))
ok=0;malos=[]
for f in fs:
    t=open(f,encoding='utf-8').read()
    if 'function RB_REG' not in t or 'SIN-REPETIR' in t: continue
    if any(t.count(a)!=1 for a,_ in R): malos.append((f,[i for i,(a,_) in enumerate(R) if t.count(a)!=1])); continue
    for a,b in R: t=t.replace(a,b)
    a=t.index('function cuenta(){'); t=t[:a]+t[a:].replace('S.hechas.length','nPub()')
    open(f,'w',encoding='utf-8').write(t); ok+=1
print('páginas:',ok,'| sin tocar:',malos[:40])
