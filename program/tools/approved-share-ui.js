(() => {
  "use strict";
  const match = location.pathname.match(/(\d{3})\s*([vd])/i);
  if (!match) return;
  const code = `${match[1]}${match[2].toUpperCase()}`;
  const phrase = "3D ve 360° interaktif gayrimenkul sunumu";
  const style = document.createElement("style");
  style.textContent = `
    #portfolioPriceBadge{position:fixed;z-index:25;top:calc(env(safe-area-inset-top,0px) + 12px);right:calc(env(safe-area-inset-right,0px) + 14px);display:inline-flex;align-items:center;justify-content:center;min-height:42px;padding:7px 12px;border:1px solid #111;border-radius:6px;background:#FEDA24;color:#111;font:700 clamp(15px,1.35vw,19px)/1.1 'Segoe UI',Arial,sans-serif;white-space:nowrap;box-shadow:0 2px 8px rgba(0,0,0,.13)}
    #infoTicker{background:#FEDA24!important;color:#111!important}
    #infoTicker .infoTickerText{color:#111!important}
    #infoTicker .infoTickerSep{color:#c51b24!important}
    #infoTicker .infoTickerIcon{background:transparent!important;color:transparent!important}
    #infoTicker .infoTickerIcon img{display:block;width:25px;height:25px;object-fit:contain}
    #modelVideoPanel.portfolio-video-expanded,#videoPanel.portfolio-video-expanded{position:fixed!important;z-index:99999!important;inset:0!important;left:0!important;top:0!important;width:100vw!important;height:100vh!important;height:100dvh!important;max-width:none!important;max-height:none!important;box-sizing:border-box!important;display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:8px!important;padding:calc(env(safe-area-inset-top,0px) + 48px) calc(env(safe-area-inset-right,0px) + 10px) calc(env(safe-area-inset-bottom,0px) + 10px) calc(env(safe-area-inset-left,0px) + 10px)!important;background:#08090b!important}
    #modelVideoPanel.portfolio-video-expanded #modelVideo,#videoPanel.portfolio-video-expanded #videoPortrait{width:auto!important;height:auto!important;max-width:100vw!important;max-height:calc(100dvh - 96px)!important;aspect-ratio:9/16!important;object-fit:contain!important;border:0!important;border-radius:0!important;clip-path:none!important;box-shadow:none!important}
    #modelVideoPanel.portfolio-video-expanded #modelVideoControls,#videoPanel.portfolio-video-expanded #videoControls{flex:0 0 30px!important}
    .portfolio-video-expand,.portfolio-video-shrink{position:absolute;z-index:100000;display:grid;place-items:center;width:34px;height:34px;min-height:34px;padding:0;border:0;border-radius:5px;background:rgba(0,0,0,.52);color:#fff;font:700 22px/1 Arial,sans-serif;cursor:pointer;touch-action:manipulation}
    .portfolio-video-expand{top:7px;right:7px}
    .portfolio-video-shrink{position:fixed;top:calc(env(safe-area-inset-top,0px) + 10px);right:calc(env(safe-area-inset-right,0px) + 10px)}
    @media(max-width:600px){#portfolioPriceBadge{font-size:16px;min-height:40px;padding:7px 10px}#infoTicker .infoTickerIcon img{width:23px;height:23px}}
  `;
  document.head.appendChild(style);
  const locationStyle = document.createElement("style");
  locationStyle.id = "approvedLocationButtonStyles";
  locationStyle.textContent = "#approvedLocationButton{position:fixed;z-index:15;left:max(12px,env(safe-area-inset-left));bottom:calc(env(safe-area-inset-bottom,0px) + 118px);display:grid;place-items:center;width:48px;height:48px;box-sizing:border-box;padding:0;border:1px solid #9da4ab;border-radius:50%;background:#fff;color:#c51b24;box-shadow:0 3px 12px rgba(24,31,38,.22);text-decoration:none;touch-action:manipulation;-webkit-tap-highlight-color:transparent}#approvedLocationButton svg{display:block;width:24px;height:24px}#approvedLocationButton:focus-visible{outline:3px solid #c51b24;outline-offset:3px}@media(max-width:600px){#approvedLocationButton{left:max(10px,env(safe-area-inset-left));bottom:calc(env(safe-area-inset-bottom,0px) + 108px)}}";
  document.head.appendChild(locationStyle);
  const validCoordinate = value => {
    if (typeof value !== "string") return null;
    const match = value.trim().match(/^([+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*,\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+))$/);
    if (!match) return null;
    const lat = Number(match[1]), lon = Number(match[2]);
    if (!Number.isFinite(lat) || !Number.isFinite(lon) || lat < -90 || lat > 90 || lon < -180 || lon > 180 || (lat === 0 && lon === 0)) return null;
    return String(lat) + ", " + String(lon);
  };
  const syncLocation = async () => {
    let button = document.getElementById("approvedLocationButton") || document.getElementById("locationButtonPilot");
    try {
      const response = await fetch(new URL("../config/active-portfolios.json", location.href), { cache: "no-store" });
      if (!response.ok) throw new Error("portfolio config unavailable");
      const data = await response.json();
      const coordinate = validCoordinate(data?.portfolios?.find(item => item?.code === code)?.coordinate);
      if (!coordinate) { button?.remove(); return; }
      if (!button) { button = document.createElement("a"); document.body.appendChild(button); }
      button.id = "approvedLocationButton";
      button.href = "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(coordinate.replace(", ", ","));
      button.target = "_blank"; button.rel = "noopener noreferrer"; button.referrerPolicy = "no-referrer";
      button.setAttribute("aria-label", code + " konumunu Google Maps’te aç");
      button.title = "Google Maps’te konumu aç"; button.hidden = false;
      if (!button.querySelector("svg")) button.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 22s8-5.25 8-12a8 8 0 1 0-16 0c0 6.75 8 12 8 12Zm0-8.4a3.6 3.6 0 1 1 0-7.2 3.6 3.6 0 0 1 0 7.2Z"/></svg>';
    } catch (error) { if (button) button.hidden = true; console.warn("Validated portfolio coordinate unavailable", error); }
  };
  syncLocation();

  document.title = phrase;
  document.querySelectorAll('meta[property="og:title"],meta[name="twitter:title"]').forEach(meta => meta.content = phrase);
  document.querySelectorAll('meta[property="og:description"],meta[name="description"]').forEach(meta => meta.remove());
  document.querySelectorAll("#infoOpen,#infoDialog").forEach(node => node.remove());

  document.querySelectorAll("#infoTicker .infoTickerIcon").forEach(icon => {
    const image = icon.querySelector("img") || document.createElement("img");
    image.src = "../media/panorama-o-nunito-approved.png";
    image.alt = "";
    image.setAttribute("aria-hidden", "true");
    if (!image.parentElement) icon.replaceChildren(image);
  });

  const formatPrice = (value, currency) => `${new Intl.NumberFormat("tr-TR").format(value)} ${currency === "USD" ? "USD" : "TL"}`;
  const existingPriceValue = document.querySelector("#livePriceValue");
  const existingPriceBadge = existingPriceValue?.closest("#livePriceBadge");
  if (existingPriceBadge) existingPriceBadge.style.visibility = "hidden";
  fetch(`../config/portfolio-prices.json?v=${Date.now()}`, { cache: "no-store" })
    .then(response => { if (!response.ok) throw new Error("price source unavailable"); return response.json(); })
    .then(data => {
      const item = data?.prices?.[code];
      const currency = data?.currencies?.[code];
      if (!Number.isSafeInteger(item) || item <= 0 || !["TRY", "USD"].includes(currency)) throw new Error("price missing or invalid");
      const existing = document.querySelector("#livePriceValue");
      if (existing) {
        existing.textContent = formatPrice(item, currency);
        const badge = existing.closest("#livePriceBadge");
        if (badge) badge.style.visibility = "";
      }
      else {
        let badge = document.querySelector("#portfolioPriceBadge");
        if (!badge) {
          badge = document.createElement("div");
          badge.id = "portfolioPriceBadge";
          badge.setAttribute("aria-label", `${code} fiyatı`);
          document.body.appendChild(badge);
        }
        badge.textContent = formatPrice(item, currency);
      }
    })
    .catch(() => { /* Fail closed: do not invent or overwrite a visible price. */ });

  const iframe = document.querySelector("#main3d");
  const fixViewer = () => {
    try {
      const doc = iframe?.contentDocument;
      if (!doc) return;
      if (doc.readyState === "loading") { doc.addEventListener("DOMContentLoaded", fixViewer, { once: true }); return; }
      doc.querySelectorAll("#propertyTitle .ref").forEach(node => {
        node.textContent = node.textContent.replace(/^\s*Ref\s*:?\s*/i, "").trim().toUpperCase();
      });
      let titleStyle = doc.getElementById("approved066TitleAlignment");
      if (!titleStyle) { titleStyle = doc.createElement("style"); titleStyle.id = "approved066TitleAlignment"; doc.head.appendChild(titleStyle); }
      titleStyle.textContent = "#propertyTitle{box-sizing:border-box!important;width:100vw!important;max-width:100vw!important;margin-left:auto!important;margin-right:auto!important;padding-left:14px!important;padding-right:14px!important;text-align:center!important}#propertyTitle .ref{display:flex!important;width:fit-content!important;margin:0 auto 9px!important}#propertyTitle .location-line,#propertyTitle .details-line,#propertyTitle .property-type-line{margin-left:auto!important;margin-right:auto!important;text-align:center!important}";
      const infoButton = doc.querySelector("#portfolioInfoButton");
      if (infoButton) { infoButton.hidden = true; infoButton.setAttribute("aria-hidden", "true"); }
      doc.querySelectorAll("#infoOpen,#infoDialog").forEach(node => node.remove());
    } catch { /* same-origin view may still be loading */ }
  };
  iframe?.addEventListener("load", fixViewer);
  fixViewer();

  const panel = document.querySelector("#modelVideoPanel,#videoPanel");
  const video = panel?.querySelector("video");
  if (!panel || !video || !(video.getAttribute("src") || video.querySelector("source[src]"))) return;
  if (panel.querySelector("#modelVideoExpand,#modelVideoShrink,.portfolio-video-expand,.portfolio-video-shrink")) return;
  const expand = document.createElement("button");
  expand.type = "button";
  expand.className = "portfolio-video-expand";
  expand.setAttribute("aria-label", "Tanıtım videosunu büyüt");
  expand.innerHTML = "<span aria-hidden=\"true\">↗</span>";
  panel.appendChild(expand);
  const shrink = document.createElement("button");
  shrink.type = "button";
  shrink.className = "portfolio-video-shrink";
  shrink.setAttribute("aria-label", "Videoyu küçült");
  shrink.textContent = "×";
  shrink.hidden = true;
  panel.appendChild(shrink);
  let expanded = false;
  const setExpanded = async value => {
    expanded = value;
    panel.classList.toggle("portfolio-video-expanded", value);
    expand.hidden = value;
    shrink.hidden = !value;
    document.body.style.overflow = value ? "hidden" : "";
    if (value && document.documentElement.requestFullscreen && !document.fullscreenElement) {
      try { await document.documentElement.requestFullscreen(); } catch { /* page-fill fallback remains active */ }
    } else if (!value && document.fullscreenElement && document.exitFullscreen) {
      try { await document.exitFullscreen(); } catch { /* page-fill close still succeeds */ }
    }
  };
  expand.addEventListener("click", () => setExpanded(true));
  shrink.addEventListener("click", () => setExpanded(false));
  video.addEventListener("click", event => {
    if (!expanded) { event.preventDefault(); event.stopPropagation(); setExpanded(true); }
  }, true);
  document.addEventListener("keydown", event => { if (event.key === "Escape" && expanded) setExpanded(false); });
})();


