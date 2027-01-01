const VERSION = '2027-01-01-v2-mobil-sunum';
const CATALOGS = {
  "villa_yesil": "https://drive.google.com/file/d/1OYSTe2xPhCDhqceYgX4a-LHa8b7ecWDz/view?usp=drivesdk",
  "villa_mavi": "https://drive.google.com/file/d/1DC_GyGerOt17JNnqK-ZrN8tXrqITlYeR/view?usp=drivesdk",
  "daire_yesil": "https://drive.google.com/file/d/13jZVIhSqbBtFTsfwquo-QQuyqZSHbo0a/view?usp=drivesdk",
  "daire_mavi": "https://drive.google.com/file/d/1CwmNinwJBsANO_s2plNR06IdP9ADsGLP/view?usp=drivesdk"
};
const ACTIONS = ['goruntulenme','bilgiler','fotograflar','video','drone','konum','maket'];
const HEADERS = {'Access-Control-Allow-Origin':'*','Access-Control-Allow-Methods':'POST, GET, OPTIONS','Cache-Control':'no-store'};
export function dayAt(time) {
  return new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Istanbul',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date(time));
}
export function destination(value) {
  try {
    const u = new URL(value);
    const allowed = ['drive.google.com','docs.google.com'].includes(u.hostname) ||
      (u.hostname === 'www.google.com' && u.pathname.startsWith('/maps')) ||
      (u.hostname === '3d-ev-modeli.github.io' && u.pathname.startsWith('/3d-evler/'));
    return allowed && u.protocol === 'https:' && !u.username && !u.password && !u.port ? u.href : null;
  } catch { return null; }
}
export const SCHEMA = [
 `CREATE TABLE IF NOT EXISTS rapor_v2_istatistik (tarih TEXT NOT NULL, ref TEXT NOT NULL, kaynak TEXT NOT NULL, islem TEXT NOT NULL, renk TEXT NOT NULL DEFAULT '', adet INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(tarih,ref,kaynak,islem,renk))`,
 `CREATE TABLE IF NOT EXISTS rapor_v2_kontrol (kimlik TEXT PRIMARY KEY, son_zaman INTEGER NOT NULL, token TEXT NOT NULL)`,
 `CREATE TABLE IF NOT EXISTS rapor_v2_bilgi (anahtar TEXT PRIMARY KEY, deger TEXT NOT NULL)`
];
async function init(db) {
  await db.batch(SCHEMA.map(sql=>db.prepare(sql)));
  await db.prepare('INSERT OR IGNORE INTO rapor_v2_bilgi (anahtar,deger) VALUES (?,?)').bind('baslangic',new Date().toISOString()).run();
}
export const UPSERT = `INSERT INTO rapor_v2_istatistik (tarih,ref,kaynak,islem,renk,adet) VALUES (?,?,?,?,?,1) ON CONFLICT(tarih,ref,kaynak,islem,renk) DO UPDATE SET adet=adet+1`;
export const CONTROL = `INSERT INTO rapor_v2_kontrol (kimlik,son_zaman,token) VALUES (?,?,?) ON CONFLICT(kimlik) DO UPDATE SET son_zaman=excluded.son_zaman,token=excluded.token WHERE rapor_v2_kontrol.son_zaman <= ?`;
export const GUARDED = `INSERT INTO rapor_v2_istatistik (tarih,ref,kaynak,islem,renk,adet) SELECT ?,?,?,?,?,1 WHERE EXISTS (SELECT 1 FROM rapor_v2_kontrol WHERE kimlik=? AND token=?) ON CONFLICT(tarih,ref,kaynak,islem,renk) DO UPDATE SET adet=adet+1`;
async function digest(secret,value) {
  const enc=new TextEncoder();
  const key=await crypto.subtle.importKey('raw',enc.encode(secret),{name:'HMAC',hash:'SHA-256'},false,['sign']);
  return Array.from(new Uint8Array(await crypto.subtle.sign('HMAC',key,enc.encode(value)))).map(b=>b.toString(16).padStart(2,'0')).join('');
}
function automated(request) {
  return /bot|crawler|spider|preview|facebookexternalhit|headless|curl|python-requests/i.test(request.headers.get('User-Agent')||'') ||
    /prefetch|prerender/i.test((request.headers.get('Purpose')||'')+' '+(request.headers.get('Sec-Purpose')||''));
}
export default {
 async fetch(request,env) {
  const u=new URL(request.url), p=u.searchParams;
  const response=(body,status=200,extra={})=>new Response(body,{status,headers:{...HEADERS,...extra}});
  if(request.method==='OPTIONS') return response(null,204);
  if(u.pathname==='/') return response('PORTFOY RAPOR SISTEMI AKTIF '+VERSION);
  if(u.pathname==='/rapor' && request.method==='GET') {
    if(!env.RAPOR_ANAHTARI || request.headers.get('Authorization')!=='Bearer '+env.RAPOR_ANAHTARI) return response('Unauthorized',401);
    try {
      if(p.get('v')==='2') {
        await init(env.DB);
        const rows=await env.DB.prepare('SELECT tarih,ref,kaynak,islem,renk,adet FROM rapor_v2_istatistik ORDER BY tarih DESC,ref').all();
        const meta=await env.DB.prepare('SELECT anahtar,deger FROM rapor_v2_bilgi').all();
        return Response.json({version:VERSION,timeZone:'Europe/Istanbul',windowMinutes:5,metadata:meta.results,records:rows.results},{headers:HEADERS});
      }
      const rows=await env.DB.prepare('SELECT tarih,ref,kaynak,islem,adet FROM istatistik ORDER BY tarih DESC,ref').all();
      return Response.json(rows.results,{headers:HEADERS});
    } catch {return response('Database error',500);}
  }
  const catalog=u.pathname==='/katalog' && request.method==='GET';
  const pdf=u.pathname==='/git' && request.method==='GET';
  const post=u.pathname==='/kaydet' && request.method==='POST';
  if(!catalog&&!pdf&&!post) return response('Not found',404);
  let ref=(p.get('ref')||'').toLowerCase(), source=pdf?'pdf':p.get('kaynak'), action=p.get('islem'), color=p.get('renk')||'', target;
  // Accept the four previously published catalog POSTs as well as reliable redirects.
  const oldCatalog=post && source==='pdf' && action==='tiklama' && /^(daire|villa)_katalog_(yesil|mavi)$/.test(ref);
  if(catalog||oldCatalog) {
    const match=oldCatalog?ref.match(/^(daire|villa)_katalog_(yesil|mavi)$/):null;
    const kind=match?match[1]:p.get('tur'); color=match?match[2]:color;
    if(!['daire','villa'].includes(kind)||!['yesil','mavi'].includes(color)) return response('Invalid parameters',400);
    ref=kind+'_katalog_'+color;source='pdf_katalog';action='giris';
    if(catalog) { target=CATALOGS[kind+'_'+color]; if(!target) return response('Catalog unavailable',503); }
  } else {
    if(!/^[0-9]{3,8}[vd]$/.test(ref)||!['pdf','maket','mobil_sunum'].includes(source)||!ACTIONS.includes(action)) return response('Invalid parameters',400);
    if(color&&!['yesil','mavi'].includes(color)) return response('Invalid color',400);
    if(pdf) {target=destination(p.get('url'));if(!target)return response('Invalid destination',400);}
    if(source==='maket' && action!=='goruntulenme') return response('Ignored');
    if(source==='mobil_sunum' && (!post || action!=='goruntulenme' || color))return response('Invalid parameters',400);
  }
  let cookie='';
  let visitor=(request.headers.get('Cookie')||'').match(/(?:^|;[ ]*)portfoy_ziyaretci=([a-f0-9-]{36})(?:;|$)/i)?.[1];
  if((catalog || (source==='pdf' && color))&&!visitor){
    visitor=crypto.randomUUID();
    cookie='portfoy_ziyaretci='+visitor+'; Path=/; Max-Age=2592000; Secure; HttpOnly; SameSite=Lax';
  }
  const finish=()=>target ? response(null,302,{Location:target,'Referrer-Policy':'no-referrer',...(cookie?{'Set-Cookie':cookie}:{})}) : response('OK');
  if(automated(request))return finish();
  try {
    await init(env.DB);
    const now=Date.now(), day=dayAt(now);
    if(source==='pdf' && color) {
      if(!env.RAPOR_ANAHTARI)return response('Counter unavailable',503);
      const identity=await digest(env.RAPOR_ANAHTARI,JSON.stringify([visitor,ref,color]));
      const token=crypto.randomUUID();
      await env.DB.batch([
        env.DB.prepare(CONTROL).bind(identity,now,token,now-300000),
        env.DB.prepare(GUARDED).bind(day,ref,'pdf','etkilesim',color,identity,token)
      ]);
    } else if(source==='pdf' && !color) {
      // Legacy PDFs have no catalog color and cannot produce the new metric.
      await env.DB.prepare(UPSERT).bind(day,ref,'pdf_eski','ham_tiklama','').run();
    } else {
      if(source==='mobil_sunum') {
        await env.DB.batch([env.DB.prepare('INSERT OR IGNORE INTO rapor_v2_bilgi (anahtar,deger) VALUES (?,?)').bind('mobil_sunum_baslangic',new Date(now).toISOString()),env.DB.prepare(UPSERT).bind(day,ref,source,action,color)]);
      } else await env.DB.prepare(UPSERT).bind(day,ref,source,action,color).run();
    }
    return finish();
  } catch {
    // Never turn a failed write into an apparent successful count.
    if(target)return response('Kayıt servisine ulaşılamadı. Lütfen tekrar deneyin.',503,{'Content-Type':'text/plain; charset=utf-8'});
    return response('Database error',500);
  }
 }
};
