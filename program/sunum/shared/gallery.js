"use strict";
const listingData=JSON.parse(document.getElementById('portfolio-data').textContent);
const expectedMediaBase='../'+String(listingData.ref).toLowerCase()+'/media/';
const sharedMediaBase=/^\.\.\/[0-9]+[vd]\/media\/$/.test(expectedMediaBase)&&listingData.mediaBase===expectedMediaBase?expectedMediaBase:'./media/';
const mediaUrl=file=>new URL(sharedMediaBase+file,location.href).href;
const photos=listingData.photos,$=id=>document.getElementById(id);
const track=$('track'),fullTrack=$('fullTrack'),galleryDialog=$('galleryDialog');
let active=0,fullscreenIndex=0;
const reduce=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp=(v)=>Math.max(0,Math.min(photos.length-1,v));
function createSlide(p,i,full){
 const slide=document.createElement(full?'div':'button');
 slide.className='slide';if(!full){slide.type='button';slide.setAttribute('aria-label',p[1]+', fotoğrafı büyüt');}
 else {slide.setAttribute('role','group');slide.setAttribute('aria-label',p[1]);}
 const picture=document.createElement('div');picture.className='picture';
 const img=document.createElement('img');img.src=mediaUrl(p[0]);img.alt=p[1]+(p[2]?' · gerçek çekim değildir':'');img.decoding='async';img.loading=i===0?'eager':'lazy';img.draggable=false;img.width=1080;img.height=1920;picture.append(img);
 if(p[2]){const label=document.createElement('span');label.className='simulation-label';label.textContent='Akşam atmosferi canlandırması';picture.append(label);}
 slide.append(picture);
 if(!full)slide.addEventListener('click',e=>{if(e.detail===0||!mainStrip.blockClick())openGallery(i);});
 return slide;
}
function createStrip(el,onIndex,mouseTap){
 let index=0,drag=null,scrollTick=0,lastWidth=0,blockedUntil=0;
 function update(i){index=clamp(i);onIndex(index);}
 function position(i,behavior=reduce()?'auto':'smooth'){
  if(!el.clientWidth)return;
  i=clamp(i);el.scrollTo({left:el.clientWidth*i,behavior});if(behavior==='auto')update(i);
 }
 function refresh(i=index){lastWidth=el.clientWidth;position(i,'auto');}
 el.addEventListener('scroll',()=>{
  if(scrollTick)return;scrollTick=requestAnimationFrame(()=>{scrollTick=0;if(el.clientWidth)update(Math.round(el.scrollLeft/el.clientWidth));});
 },{passive:true});
 el.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();position(index+(e.key==='ArrowRight'?1:-1));}});
 el.addEventListener('pointerdown',e=>{
  if(e.pointerType!=='mouse'||e.button!==0)return;
  drag={x:e.clientX,scroll:el.scrollLeft,index:Math.round(el.scrollLeft/el.clientWidth)};
  el.classList.add('dragging');el.setPointerCapture(e.pointerId);e.preventDefault();
 });
 el.addEventListener('pointermove',e=>{if(drag)el.scrollLeft=drag.scroll-(e.clientX-drag.x);},{passive:true});
 el.addEventListener('pointerup',e=>{
  if(!drag)return;const d=drag;drag=null;el.classList.remove('dragging');
  const dx=e.clientX-d.x;
  blockedUntil=performance.now()+300;
  if(Math.abs(dx)<8&&mouseTap){position(d.index,'auto');mouseTap(d.index);return;}
  const target=Math.abs(dx)>Math.min(60,el.clientWidth*.13)?d.index+(dx<0?1:-1):d.index;position(target);
 });
 el.addEventListener('pointercancel',()=>{if(drag){const i=drag.index;drag=null;el.classList.remove('dragging');position(i);}});
 window.addEventListener('resize',()=>{if(el.clientWidth&&el.clientWidth!==lastWidth)refresh();},{passive:true});
 return {position,refresh,blockClick:()=>performance.now()<blockedUntil};
}
function updateGallery(i=active){
 active=clamp(i);$('count').textContent=(active+1)+' / '+photos.length;$('caption').textContent=photos[active][1];$('prev').disabled=active===0;$('next').disabled=active===photos.length-1;
}
const mainStrip=createStrip(track,updateGallery,openGallery),fullStrip=createStrip(fullTrack,i=>{fullscreenIndex=i;$('fullCounter').textContent=(i+1)+' / '+photos.length;});
photos.forEach((p,i)=>{track.append(createSlide(p,i,false));fullTrack.append(createSlide(p,i,true));});
function openGallery(i){
 if(galleryDialog.open)return;
 fullscreenIndex=clamp(i);$('fullCounter').textContent=(fullscreenIndex+1)+' / '+photos.length;galleryDialog.showModal();document.body.style.overflow='hidden';fullStrip.refresh(fullscreenIndex);$('closeGallery').focus({preventScroll:true});
}
$('closeGallery').onclick=()=>galleryDialog.close();
galleryDialog.addEventListener('close',()=>{
 document.body.style.overflow='';mainStrip.refresh(fullscreenIndex);track.focus({preventScroll:true});
});
$('prev').onclick=()=>mainStrip.position(active-1);$('next').onclick=()=>mainStrip.position(active+1);
function refreshGallery(){mainStrip.refresh(active);updateGallery(active);}
refreshGallery();
