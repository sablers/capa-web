# capa-web

Landing, privacy policy, terms and support pages for **Capa: AI Photo Studio**, served at https://www.heycapa.com via GitHub Pages.

- `site/` is the published folder (static HTML/CSS, no build step at deploy). Pages: `/`, `/support/`, `/privacy/`, `/terms/`, `404.html`. The app links `/privacy`, `/terms`, `/support` (capa-ios `AppBrand.swift`).
- 9 languages, same set as the app: English at `/`, then `/ko/`, `/ja/`, `/zh-hans/`, `/zh-hant/`, `/es/`, `/fr/`, `/de/`, `/pt-br/`. Every page has hreflang alternates, the sitemap lists them, and a globe menu switches language. On a first visit to an English page the browser language picks the page once; a choice made in the menu is remembered (localStorage `capa-lang`).
- Copy lives in `tools/i18n/<lang>.py` (same keys as `en.py`; the build fails if a language misses one). Edit, run `python3 tools/build.py`, commit `site/`. Write each language natively, not as a translation; legal sections may differ per country (Korea PIPA, GDPR, LGPD, APPI, Taiwan PDPA).
- Voice per language follows the app: ko 해요체, ja です・ます, zh 你, es tú, fr vous, de du, pt-BR você. Product name: 카파 / カパ / 卡帕 in CJK, Capa elsewhere.
- `site/CNAME` = `www.heycapa.com`. Apex `heycapa.com` redirects to www (GitHub Pages).
- Deploy: push to `main` → `.github/workflows/pages.yml` publishes `site/`.
- DNS: heycapa.com is delegated to our Technitium (ns1/ns2.whitekiwi.link), not Porkbun. Records live in infra `services/technitium/terraform/public-zones.json`: apex A/AAAA → GitHub Pages IPs, `www` CNAME → `sablers.github.io`, `api` → edge.whitekiwi.link (capa-server).
- Colours follow [sablers/capa-design](https://github.com/sablers/capa-design) tokens. Screens and icon come from its `specimens/` and `brand/`.
- Local preview: `cd site && python3 -m http.server 8000`.
- Contact: support@sablers.com (support), dev@sablers.com (development).
