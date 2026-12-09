# Bezpečnostní hlavičky (Cloudflare + GitHub Pages)

GitHub Pages na běžných stránkách neposílá HSTS, CSP ani `X-Frame-Options`. GitHubův vlastní 404 ano — proto sken vypadá, že web je „napůl zabezpečený“.

Řešení: **doménu přes Cloudflare proxy** (oranžový mráček) a hlavičky doplnit u edge.

## 1. DNS přes Cloudflare

1. Přidej zónu `poslusnehlasim.cz` do Cloudflare (Free stačí).
2. U registrátora přepni nameservery na Cloudflare.
3. V **DNS** nastav záznamy na GitHub Pages a zapni **Proxied** (oranžový mráček):

| Typ | Jméno | Hodnota |
|-----|-------|---------|
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |
| CNAME | `www` | `marketajedlick.github.io` |

4. **SSL/TLS → Overview:** režim **Full (strict)** (GitHub má platný certifikát). **Ne Flexible** — s GitHub „Enforce HTTPS“ vznikne redirect loop (301 na stejnou URL).
5. V GitHubu **Settings → Pages → Custom domain** nech `poslusnehlasim.cz` — ověření projde i přes proxy. **Obnova certifikátu** ale občas selže (Cloudflare proxy); při chybě dočasně DNS only, viz workflow `site-health.yml`.

## Monitoring

Denní GitHub Actions workflow [`.github/workflows/site-health.yml`](../.github/workflows/site-health.yml) kontroluje HTTP 200 homepage a stav certifikátu v GitHub Pages API. Při selhání (web nedostupný, certifikát ne `approved`, expirace za méně než 7 dní) workflow spadne a GitHub pošle e-mail watcherům repa. Lokálně: `./scripts/check-site-health.sh`.

## 2. HSTS (doporučeno mimo Transform Rules)

**SSL/TLS → Edge Certificates → HTTP Strict Transport Security (HSTS):**

- Enable HSTS
- Max Age: 12 months
- Include subdomains: ano
- Preload: ano (až po ověření, že vše běží přes HTTPS)

## 3. Ostatní hlavičky — Transform Rule

**Rules → Transform Rules → Modify response header → Create rule**

| Pole | Hodnota |
|------|---------|
| Rule name | `Security headers` |
| When | `Hostname equals poslusnehlasim.cz` **OR** `Hostname equals www.poslusnehlasim.cz` |
| Then | **Set static** — pro každou hlavičku z [`headers.txt`](headers.txt) (bez řádků s `#`) |

Postup v UI: u každého řádku `Název: hodnota` přidej akci **Set static** → Header name / Value.

HSTS můžeš vynechat, pokud ho máš z kroku 2 (neduplikovat).

### CSP a web

Politika v `headers.txt` počítá s tím, co web reálně používá:

- inline skripty (listování stránek, cookies, odběr) → `'unsafe-inline'`
- Google Analytics po souhlasu → `googletagmanager.com`, `google-analytics.com`
- Cloudflare Web Analytics (automatický beacon) → `static.cloudflareinsights.com` v `script-src`; reporty jdou na `/cdn-cgi/rum` (`connect-src 'self'`)
- odběr → `poslusnehlasim-odebir.pages.dev`, `*.ecomailapp.cz`
- Stripe jen jako odkaz (žádný iframe) → není v `frame-src`

Nejdřív můžeš nasadit **Report-Only** variantu: v Transform Rule použij hlavičku `Content-Security-Policy-Report-Only` se stejnou hodnotou, sleduj konzoli prohlížeče, pak přepni na `Content-Security-Policy`.

**Obrázky v newsletteru:** hlavička `Cross-Origin-Resource-Policy` musí být `cross-origin`, ne `same-site`. Jinak náhled kampaně v Ecomailu neukáže Švejka (URL `/static/favicon.png` sice funguje v prohlížeči, ale z domény `ecomailapp.cz` prohlížeč obrázek zablokuje).

### Cache TTL pro `/static/*` (PageSpeed: „Use efficient cache lifetimes“)

GitHub Pages posílá na assety `Cache-Control: max-age=14400` (4 h). Lighthouse to hlásí u fontů a CSS. CSS má fingerprint `?v=…`, fonty se skoro nemění, takže u edge nastav dlouhou TTL.

**Rules → Transform Rules → Modify response header → Create rule**

| Pole | Hodnota |
|------|---------|
| Rule name | `Static cache` |
| When | `(Hostname equals poslusnehlasim.cz OR Hostname equals www.poslusnehlasim.cz)` **AND** `URI Path starts with /static/` |
| Then | **Set static** `Cache-Control` = `public, max-age=31536000, immutable` |

HTML stránky nech krátké (GH default / Cloudflare). Po změně fontů bez nového jména souboru: Cloudflare → Caching → Purge `/static/fonts/*`.

Co v `/static/` má `?v=hash` (mění se URL při každé změně obsahu): CSS, JS, `ph-fav.svg`. Bez hashe: fonty, `favicon.png`, `apple-touch-icon.png`, `svejk-terra.png`, loga. Ty se u vracejících se návštěvníků po změně neprojeví až rok — při úpravě je **přejmenuj** (nebo jim přidej `?v=` v buildu), purge na Cloudflare prohlížečovou cache nesmaže.

## 4. Alternativa: `_headers` (jen Cloudflare Pages)

Soubor [`_headers`](_headers) platí **jen** když hlavní web hostuješ na **Cloudflare Pages**, ne na GitHub Pages. U GH Pages se `_headers` neaplikuje (zůstane jen jako soubor v repu) — cache i security řeš Transform Rules výše.

## 5. Ověření

```bash
./scripts/check-security-headers.sh
./scripts/check-static-cache.sh
# robots.txt (Cloudflare Managed content musí být vypnutý):
./scripts/check-robots.sh
# nebo konkrétní URL:
./scripts/check-security-headers.sh https://poslusnehlasim.cz/vydani/2026-07-03/
```

Očekávané hlavičky po nasazení: `strict-transport-security`, `content-security-policy`, `x-frame-options`, `x-content-type-options`, `referrer-policy`. U `/static/*` navíc `cache-control` s `max-age` ≥ 30 dní (ideálně rok + `immutable`).

Skript akceptuje i `Content-Security-Policy-Report-Only` (varování, ne chyba). Po ověření v prohlížeči přepni na vynucující `Content-Security-Policy`.

## 6. security.txt

Export webu generuje `/.well-known/security.txt` (kontakt pro reporty zranitelností). Ověření:

```bash
curl -sS https://poslusnehlasim.cz/.well-known/security.txt
```

## 7. API odběru

Worker `poslusnehlasim-odebir.pages.dev` běží zvlášť na Cloudflare Pages — hlavičky z této zóny se na něj nevztahují. CORS řeší `ALLOWED_ORIGIN` ve [`workers/wrangler.toml`](../../workers/wrangler.toml). Worker sám posílá `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` a restriktivní CSP u JSON odpovědí.

## 8. robots.txt — vypnout Managed content (důležité pro SEO a AI)

Cloudflare umí **automaticky předřadit** blok `# BEGIN Cloudflare Managed content` do `robots.txt`. Ten pro AI boty (`GPTBot`, `ClaudeBot`, `Google-Extended`, …) vkládá `Disallow: /` **nad** Allow pravidla z GitHub Pages exportu. Crawlery pak čtou blokaci dřív než povolení.

**Oprava (jednorázově v dashboardu):**

1. Cloudflare → zóna `poslusnehlasim.cz`
2. **AI Crawl Control** (někdy **AI Audit** nebo **Security → Bots**)
3. **Managed robots.txt** → **Off** (případně „Disable robots.txt configuration“)
4. Po ~30 s ověř: `curl -sS https://poslusnehlasim.cz/robots.txt` — **nesmí** obsahovat `BEGIN Cloudflare Managed content`

Origin soubor generuje `export-pages` (`svejk/build/seo.py`): explicitní `Allow: /` pro AI boty, `Content-Signal: search=yes,ai-train=no` u `User-agent: *`, odkaz na sitemap a `llms.txt`.

```bash
./scripts/check-robots.sh
```

Volitelně (API): Bot Management `is_robots_txt_managed: false`, `cf_robots_variant: "off"`.
