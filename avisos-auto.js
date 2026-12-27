/* 23-dic-2026: mantiene vivos los avisos de cada teléfono. Al abrir la caja renueva el registro si venció,
   y si este teléfono no los tiene, o nadie recibe los recibos, lo dice con un botón. */
(function(){
const FN='https://pumdulcvvnxsdagnysur.supabase.co/functions/v1/aviso',VAPID='BMxsrBZH1PoJ9UF8k9iRYwJUI8yxKempdr9I1xLpAfNHrztr4wPnkRnS8nu9wWMUlgoYl5MJvsBymtY_ECAxlC0',LS='rb-canales';
let clave='',enCurso=null,quien='';
try{quien=localStorage.getItem('rb-quien')||''}catch(e){}
const b64=s=>{s=s.replace(/-/g,'+').replace(/_/g,'/');s+='='.repeat((4-s.length%4)%4);return Uint8Array.from(atob(s),c=>c.charCodeAt(0))};
const llama=o=>fetch(FN,{method:'POST',headers:{Authorization:'Bearer '+clave,apikey:clave,'Content-Type':'application/json'},body:JSON.stringify(o)}).then(r=>r.json());
const canales=()=>{try{return JSON.parse(localStorage.getItem(LS))||[]}catch(e){return[]}};
try{if(!localStorage.getItem('rb-limpio-2312')){localStorage.setItem(LS,JSON.stringify(canales().filter(c=>c!=='recibos')));localStorage.setItem('rb-limpio-2312','1')}}catch(e){} /* una vez: quita los recibos de teléfonos que no son Búnker Nº1 */
const guarda=c=>{try{localStorage.setItem(LS,JSON.stringify([...new Set([...canales(),c])]))}catch(e){}};
async function sub(canal){
  const reg=await navigator.serviceWorker.register('sw.js');await navigator.serviceWorker.ready;
  for(let i=0;i<2;i++){
    let s=await reg.pushManager.getSubscription();if(!s)s=await reg.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:b64(VAPID)});
    const r=await llama({accion:'sub',canal,sub:s.toJSON(),quien:(quien?quien+' · ':'')+navigator.userAgent.replace('Mozilla/5.0 ','').slice(0,34)});
    if(r.ok){guarda(canal);return true}
    if(!r.muerto)throw new Error(r.error||'error');
    await s.unsubscribe();
  }
  throw new Error('el registro sigue vencido');
}
/* de uno en uno: varios toques seguidos creaban registros repetidos que después vencían */
const activar=canal=>(enCurso=(enCurso||Promise.resolve()).catch(()=>{}).then(()=>sub(canal)));
function cartel(id,texto,boton,alTocar){
  if(document.getElementById(id))return;const d=document.createElement('div');d.id=id;d.style.cssText='background:#f0a95a;color:#111;padding:14px;border-radius:12px;margin:12px 14px;font:600 17px/1.35 system-ui,sans-serif';
  const p=document.createElement('div');p.textContent=texto;d.append(p);
  if(boton){const b=document.createElement('button');b.type='button';b.textContent=boton;b.style.cssText='display:block;width:100%;margin-top:10px;padding:14px;border:0;border-radius:10px;background:#c2001f;color:#fff;font:800 18px system-ui,sans-serif';
    b.onclick=async()=>{b.disabled=true;b.textContent='Activando…';try{await alTocar();d.style.background='#4fbf7f';p.textContent='✅ Listo: este teléfono ya recibe los avisos.';b.remove();setTimeout(()=>d.remove(),6000)}catch(e){b.disabled=false;b.textContent=boton;p.textContent='⚠ '+e.message}};d.append(b)}
  const a=document.createElement('a');a.href='avisos-prueba.html';a.textContent='¿No te suenan? Haz la prueba aquí';a.style.cssText='display:block;margin-top:12px;color:#111;font-size:16px';d.append(a);
  const h=document.querySelector('header');h?h.after(d):document.body.prepend(d);
}
const permiso=async()=>{if(await Notification.requestPermission()!=='granted')throw new Error('No diste permiso. En Chrome toca los 3 puntitos, Configuración, Notificaciones, y permite rastrobunker.github.io.')};
async function revisar(k,rol,nombre){
  clave=k;if(nombre){quien=nombre;try{localStorage.setItem('rb-quien',nombre)}catch(e){}}
  if(!('serviceWorker' in navigator)||!('PushManager' in window)||!('Notification' in window))return;
  if(Notification.permission==='granted'){for(const c of new Set(['avisos',...canales()]))await activar(c).catch(e=>console.warn('avisos',c,e))}
  else{ /* 26-dic: antes se saltaba a quien usaba ntfy, pero ntfy ya no entrega */
    /* pide el permiso solo, apenas entran; si el teléfono exige un toque (iPhone), sale con el primer toque en cualquier parte */
    const avisa=()=>cartel('avNo','🔔 Este teléfono no está recibiendo los avisos de venta.'+(Notification.permission==='denied'?' Las notificaciones están bloqueadas: en Chrome toca los 3 puntitos, Configuración, Notificaciones, y permite rastrobunker.github.io.':''),Notification.permission==='denied'?'':'ACTIVAR AVISOS',async()=>{await permiso();await activar('avisos')});
    const pide=async()=>{if(await Notification.requestPermission()!=='granted')return false;await activar('avisos');const c=document.getElementById('avNo');if(c)c.remove();return true};
    if(Notification.permission==='denied')avisa();
    else pide().catch(()=>false).then(ok=>{if(ok)return;avisa();if(Notification.permission==='default')document.addEventListener('click',e=>{if(!e.target.closest('#avNo,#avRec'))pide().catch(()=>{})},{once:true})});
  }
  /* los recibos son solo del teléfono de Búnker Nº1 y se activan únicamente en avisos.html?p=bunker1 */
}
window.RBAvisos={activar:(k,c)=>{clave=k;return activar(c)},revisar};
})();
