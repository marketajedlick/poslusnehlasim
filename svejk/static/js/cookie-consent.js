(function () {
  var STORAGE_KEY = "ph_cookie_consent";
  var GA_ID = "G-DV9Y4JXX05";
  // Měří se jen živý web, ne lokální náhledy (localhost, 127.0.0.1).
  var LIVE_HOSTS = ["poslusnehlasim.cz", "www.poslusnehlasim.cz"];

  function gtag() {
    window.dataLayer.push(arguments);
  }

  function loadGA() {
    if (LIVE_HOSTS.indexOf(window.location.hostname) === -1) return;
    if (window.__phGaLoaded) return;
    window.__phGaLoaded = true;
    gtag("consent", "update", {
      ad_storage: "denied",
      ad_user_data: "denied",
      ad_personalization: "denied",
      analytics_storage: "granted"
    });
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + GA_ID;
    document.head.appendChild(s);
    gtag("js", new Date());
    gtag("config", GA_ID);
  }

  function denyConsent() {
    gtag("consent", "update", {
      ad_storage: "denied",
      ad_user_data: "denied",
      ad_personalization: "denied",
      analytics_storage: "denied"
    });
  }

  function saveChoice(value) {
    try { localStorage.setItem(STORAGE_KEY, value); } catch (e) {}
  }

  function getChoice() {
    try { return localStorage.getItem(STORAGE_KEY); } catch (e) { return null; }
  }

  function banner() {
    return document.getElementById("cookie-consent");
  }

  function showBanner() {
    var el = banner();
    if (el) el.hidden = false;
  }

  function hideBanner() {
    var el = banner();
    if (el) el.hidden = true;
  }

  function applyStoredChoice() {
    var choice = getChoice();
    if (choice === "granted") {
      loadGA();
      hideBanner();
      return true;
    }
    if (choice === "denied") {
      denyConsent();
      hideBanner();
      return true;
    }
    return false;
  }

  window.phOpenCookieSettings = function () {
    try { localStorage.removeItem(STORAGE_KEY); } catch (e) {}
    denyConsent();
    window.__phGaLoaded = false;
    showBanner();
  };

  document.addEventListener("DOMContentLoaded", function () {
    if (applyStoredChoice()) return;
    showBanner();

    document.getElementById("cookie-accept")?.addEventListener("click", function () {
      saveChoice("granted");
      loadGA();
      hideBanner();
    });

    document.getElementById("cookie-reject")?.addEventListener("click", function () {
      saveChoice("denied");
      denyConsent();
      hideBanner();
    });
  });
})();
