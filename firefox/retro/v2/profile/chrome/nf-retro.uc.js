/* Webscape Netfarer: RETRO interface, optional JS layer (stage 1).
 * Loaded into each browser window by app/nf-retro.cfg (autoconfig), only when
 * netfarer.retro.enabled is true. userChrome.css works without this file; this
 * adds what CSS cannot make:
 *   - Search and Security buttons (Firefox has no such toolbar widgets)
 *   - a clickable throbber well (opens the Beacon page)
 *   - a real status bar: padlock | progress meter | status text ("Document: Done")
 * Cheap by design: no timers, no polling; it reacts to progress events only, and
 * writes the meter only when the whole-percent value changes.
 */
"use strict";
(function (win) {
  const doc = win.document;
  const root = doc.documentElement;
  if (root.getAttribute("windowtype") !== "navigator:browser" || root.hasAttribute("nf-retro-js")) {
    return;
  }
  const Ci = Components.interfaces;
  // The window's own lazy global works in 140 and 160. The module moved from
  // resource:///modules/ (140) to moz-src:///browser/components/customizableui/
  // (160), so only fall back to an import when the global is missing.
  let CustomizableUI = win.CustomizableUI;
  if (!CustomizableUI) {
    for (const url of ["moz-src:///browser/components/customizableui/CustomizableUI.sys.mjs",
                       "resource:///modules/CustomizableUI.sys.mjs"]) {
      try { ({ CustomizableUI } = ChromeUtils.importESModule(url)); break; } catch (e) {}
    }
  }
  const BEACON = "https://github.com/spacemonkeyboom/Beacon-OS";
  const PREF = "netfarer.retro.enabled";

  // ---------- toolbar widgets (created once per session, shared by all windows) ----------
  function widget(id, label, tooltiptext, run) {
    if (CustomizableUI.getWidget(id)?.provider === CustomizableUI.PROVIDER_API) {
      return;
    }
    try {
      CustomizableUI.createWidget({
        id, label, tooltiptext, type: "button", removable: true,
        defaultArea: CustomizableUI.AREA_NAVBAR,
        onCommand(ev) { try { run(ev.target.ownerGlobal, ev); } catch (e) { console.error(e); } },
      });
    } catch (e) { console.error("nf-retro widget " + id, e); }
  }
  widget("nf-search-button", "Search", "Search the web", w => {
    if (w.SearchUIUtils?.webSearch) { w.SearchUIUtils.webSearch(w); }   // Firefox 160
    else if (w.BrowserSearch?.webSearch) { w.BrowserSearch.webSearch(); } // older
    else { w.gURLBar.select(); }
  });
  widget("nf-security-button", "Security", "Security information for this page", w => {
    if (w.BrowserCommands?.pageInfo) { w.BrowserCommands.pageInfo(null, "securityTab"); }
    else if (w.BrowserPageInfo) { w.BrowserPageInfo(null, "securityTab"); }
  });
  widget("nf-throbber-button", "Netfarer", "Beacon home page", w => {
    w.openTrustedLinkIn(BEACON, "current");
  });

  // ---------- status bar ----------
  const sb = doc.createXULElement("hbox");
  sb.id = "nf-statusbar";
  sb.setAttribute("security", "none");
  const lock = doc.createXULElement("box");
  lock.id = "nf-status-lock";
  const meter = doc.createXULElement("box");
  meter.id = "nf-status-meter";
  const bar = doc.createXULElement("box");
  bar.id = "nf-status-bar";
  meter.append(bar);
  const text = doc.createXULElement("label");
  text.id = "nf-status-text";
  text.setAttribute("crop", "end");
  sb.append(lock, meter, text);
  doc.getElementById("browser").after(sb);

  let busy = false, pct = -1, shown = null;
  function setPct(p) {
    p = Math.max(0, Math.min(100, p | 0));
    if (p !== pct) { pct = p; bar.style.width = p + "%"; }
  }
  const panel = doc.getElementById("statuspanel");
  const plabel = doc.getElementById("statuspanel-label");
  function updateText() {
    let t = "";
    if (panel && !panel.hasAttribute("inactive") && plabel) { t = plabel.value || ""; }
    if (!t && !busy) { t = "Document: Done"; }
    if (t !== shown) { shown = t; text.setAttribute("value", t); }
  }
  if (panel && plabel) {
    new win.MutationObserver(updateText).observe(panel, { attributes: true, attributeFilter: ["inactive"] });
    new win.MutationObserver(updateText).observe(plabel, { attributes: true, attributeFilter: ["value"] });
  }
  function setSecurity(state, uri) {
    let s = "insecure";
    const scheme = uri?.scheme || "";
    if (!/^https?$/.test(scheme)) { s = "none"; }
    else if (state & Ci.nsIWebProgressListener.STATE_IS_BROKEN) { s = "broken"; }
    else if (state & Ci.nsIWebProgressListener.STATE_IS_SECURE) { s = "secure"; }
    if (sb.getAttribute("security") !== s) { sb.setAttribute("security", s); }
  }
  function syncToTab() {
    const b = win.gBrowser.selectedBrowser;
    busy = win.gBrowser.selectedTab.hasAttribute("busy");
    setPct(0);
    let state = 0;
    try { state = b.securityUI?.state || 0; } catch (e) {}
    setSecurity(state, b.currentURI);
    updateText();
  }
  const WPL = Ci.nsIWebProgressListener;
  const listener = {
    QueryInterface: ChromeUtils.generateQI(["nsIWebProgressListener", "nsISupportsWeakReference"]),
    onStateChange(wp, req, flags) {
      if (!wp.isTopLevel || !(flags & WPL.STATE_IS_NETWORK)) { return; }
      if (flags & WPL.STATE_START) { busy = true; setPct(0); updateText(); }
      else if (flags & WPL.STATE_STOP) { busy = false; setPct(0); updateText(); }
    },
    onProgressChange(wp, req, cs, ms, curTotal, maxTotal) {
      if (busy && maxTotal > 0) { setPct((100 * curTotal) / maxTotal); }
    },
    onLocationChange(wp, req, location) {
      if (wp && wp.isTopLevel) { setSecurity(0, location); }
    },
    onSecurityChange(wp, req, state) {
      setSecurity(state, win.gBrowser.selectedBrowser.currentURI);
    },
    onStatusChange() {},
    onContentBlockingEvent() {},
  };
  win.gBrowser.addProgressListener(listener);
  win.gBrowser.tabContainer.addEventListener("TabSelect", syncToTab);
  syncToTab();

  // ---------- live Retro/Modern switch ----------
  function applyPref() {
    const on = Services.prefs.getBoolPref(PREF, false);
    if (on) { root.setAttribute("nf-retro-js", ""); } else { root.removeAttribute("nf-retro-js"); }
    sb.hidden = !on;
    for (const id of ["nf-search-button", "nf-security-button", "nf-throbber-button"]) {
      const el = doc.getElementById(id);
      if (el) { el.hidden = !on; }
    }
  }
  const prefObs = { observe: applyPref };
  Services.prefs.addObserver(PREF, prefObs);
  applyPref();
  win.addEventListener("unload", () => {
    Services.prefs.removeObserver(PREF, prefObs);
    try { win.gBrowser.removeProgressListener(listener); } catch (e) {}
  }, { once: true });

})(window);
