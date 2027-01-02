'use strict';
let videoUrl=null,externalVideoUrl=null;
function canonicalRef(value){const m=String(value||'').toLowerCase().match(/^0*(\d+)([vd])$/);return m?String(Number(m[1]))+m[2]:'';}
function matchRecord(obj,ref){
 if(!obj||typeof obj!=='object')return undefined;
 const key=Object.keys(obj).find(k=>canonicalRef(k)===ref);
 return key===undefined?undefined:obj[key];
}
const programBase=new URL('../../',location.href);
async function jsonConfig(filename){
 const r=await fetch(new URL('config/'+filename,programBase),{cache:'no-store'});
 if(!r.ok)throw new Error('config '+r.status);
 return r.json();
}
function validCoordinateLink(raw){
 try{
  const u=new URL(raw);
  if(u.protocol!=='https:'||!['www.google.com','maps.google.com'].includes(u.hostname))return null;
  const q=u.searchParams.get('query')||u.searchParams.get('q')||'';
  const m=q.match(/^(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)$/);
  if(!m||Math.abs(Number(m[1]))>90||Math.abs(Number(m[2]))>180)return null;
  return u.href;
 }catch{return null}
}
function validExternalVideo(raw){
 try{const u=new URL(raw);return u.protocol==='https:'&&u.hostname==='drive.google.com'?u.href:null}catch{return null}
}
async function loadListing(){
 const state=$('listingState'),canonical=canonicalRef(listingData.ref);
 try{
  if(!canonical)throw new Error('ref');
  const [pc,links]=await Promise.all([jsonConfig(listingData.priceSource==='mobile'?'mobile-prices.json':'portfolio-prices.json'),jsonConfig('video-links.json')]);
  if(!pc.prices||!pc.currencies||!links.statuses)throw new Error('config schema');
  if(String(matchRecord(links.statuses,canonical)||'').trim()){
   state.textContent='Bu portföy artık aktif değil.';return;
  }
  const price=Number(matchRecord(pc.prices,canonical)),currency=matchRecord(pc.currencies,canonical),unit={TRY:'TL',USD:'USD',EUR:'EUR'}[currency];
  if(!Number.isFinite(price)||price<=0||!unit)throw new Error('price');
  const rawCit=matchRecord(pc.citizenship,canonical);const cit=String(rawCit??'').trim().toLocaleLowerCase('tr');const citEl=$('citizenshipValue');if(citEl)citEl.textContent=['var','uygun','evet'].includes(cit)?'Uygun':['yok','uygun değil','hayır'].includes(cit)?'Uygun değil':'Teyit edilecek';
  const priceEl=$('listingPrice');priceEl.replaceChildren(document.createTextNode(new Intl.NumberFormat('tr-TR',{maximumFractionDigits:2}).format(price)+' '));const span=document.createElement('span');span.textContent=unit;priceEl.append(span);
  const webVideo=matchRecord(links.webVideos,canonical),external=validExternalVideo(matchRecord(links.videos,canonical));
  if(typeof webVideo==='string'&&/^\.?\/?media\/[a-zA-Z0-9_.-]+\.mp4$/.test(webVideo))videoUrl=new URL(webVideo,programBase).href;
  externalVideoUrl=external;
  if(typeof listingData.fullVideo==='string'&&/^[a-zA-Z0-9_.-]+\.mp4$/.test(listingData.fullVideo))videoUrl=mediaUrl(listingData.fullVideo);
  if(videoUrl){
   const video=$('video');
   const hdrFile=listingData.fullVideoHDR;
   const hdrSupported=typeof hdrFile==='string'&&/^[a-zA-Z0-9_.-]+\.mp4$/.test(hdrFile)&&matchMedia('(dynamic-range: high)').matches&&(video.canPlayType('video/mp4; codecs="hvc1.2.4.L153.B0"')||video.canPlayType('video/mp4; codecs="hvc1"'));
   const hdrUrl=hdrSupported?mediaUrl(hdrFile):null;
   video.src=hdrUrl||videoUrl;
   if(hdrUrl)video.addEventListener('error',()=>{const wasPlaying=!video.paused;video.src=videoUrl;if(wasPlaying)video.play().catch(()=>{});},{once:true});

  }
  if(videoUrl||external)$('videoBtn').hidden=false;
  const loc=validCoordinateLink(matchRecord(pc.locations,canonical))||validCoordinateLink(matchRecord(links.locations,canonical))||validCoordinateLink(listingData.verifiedLocation);
  if(loc){const a=$('locationBtn');a.href=loc;a.hidden=false;}
  state.hidden=true;$('listing').hidden=false;refreshGallery();recordMobileVisit(canonical);
 }catch(error){state.textContent='Portföy bilgileri şu anda doğrulanamıyor.';console.warn(error);}
}

let videoScrollY=0;
$('videoBtn').onclick=()=>{
 if(!videoUrl){if(externalVideoUrl)window.open(externalVideoUrl,'_blank','noopener');return;}
 videoScrollY=window.scrollY;$('videoDialog').showModal();document.body.style.overflow='hidden';
 $('closeVideo').focus({preventScroll:true});$('video').play().catch(()=>{});
};
$('closeVideo').onclick=()=>$('videoDialog').close();
$('videoDialog').addEventListener('close',()=>{
 $('video').pause();document.body.style.overflow='';window.scrollTo({top:videoScrollY,behavior:'instant'});$('videoBtn').focus({preventScroll:true});
});
function recordMobileVisit(ref){
 if(!['75v','18d','76d'].includes(ref))return; // only explicitly authorized mobile presentations
 const variant=listingData.variant==='firdevs'?'firdevs':'murat';
 const key='propex-mobil-sunum-'+ref+'-'+variant;
 let sent=false;
 const send=async()=>{
  if(sent||document.visibilityState!=='visible')return;
  sent=true;
  try{const prev=Number(sessionStorage.getItem(key)||0);if(Date.now()-prev<300000)return;}catch{}
  const url=new URL('https://portfoy-rapor.muratkahveci73.workers.dev/kaydet');
  url.searchParams.set('ref',String(listingData.ref).toLowerCase());url.searchParams.set('kaynak','mobil_sunum');url.searchParams.set('islem','goruntulenme');
  try{const response=await fetch(url,{method:'POST',keepalive:true,credentials:'omit',referrerPolicy:'no-referrer'});if(response.ok)try{sessionStorage.setItem(key,String(Date.now()))}catch{};}catch{}
 };
 if(document.visibilityState==='visible')send();else document.addEventListener('visibilitychange',send,{once:true});
}
loadListing();
