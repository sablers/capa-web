#!/usr/bin/env python3
"""Generates site/**/index.html for every language. Run: python3 tools/build.py

Copy lives in tools/i18n/<lang>.py (one dict per language, same shape as en.py).
English is served at /, every other language under its own prefix (/ko/, /ja/, ...).
"""
import html
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent / "site"
DOMAIN = "https://www.heycapa.com"
EMAIL = "support@sablers.com"

# (module file, BCP 47 tag for hreflang/lang, URL prefix, og:locale)
LANGS = [
    ("en", "en", "", "en_US"),
    ("ko", "ko", "ko", "ko_KR"),
    ("ja", "ja", "ja", "ja_JP"),
    ("zh_hans", "zh-Hans", "zh-hans", "zh_CN"),
    ("zh_hant", "zh-Hant", "zh-hant", "zh_TW"),
    ("es", "es", "es", "es_ES"),
    ("fr", "fr", "fr", "fr_FR"),
    ("de", "de", "de", "de_DE"),
    ("pt_br", "pt-BR", "pt-br", "pt_BR"),
]
PAGES = ["", "support/", "privacy/", "terms/"]
SEP = {"ja": "：", "zh_hans": "：", "zh_hant": "：", "fr": "\u202f: "}


def load(mod):
    spec = importlib.util.spec_from_file_location(mod, HERE / "i18n" / f"{mod}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.C


C = {mod: load(mod) for mod, *_ in LANGS}


def check_shape(ref, other, path=""):
    """Every language must have the same keys and list lengths as English."""
    if isinstance(ref, dict):
        assert isinstance(other, dict) and set(ref) == set(other), f"keys differ at {path}: {set(ref) ^ set(other)}"
        for k in ref:
            check_shape(ref[k], other[k], f"{path}.{k}")
    elif isinstance(ref, list) and path.endswith(".sections"):
        return  # legal sections follow each country's law and may differ in number
    elif isinstance(ref, list):
        assert isinstance(other, list) and len(ref) == len(other), f"length differs at {path}"
        for i, (a, b) in enumerate(zip(ref, other)):
            check_shape(a, b, f"{path}[{i}]")


for mod, *_ in LANGS[1:]:
    check_shape(C["en"], C[mod], mod)


def base(prefix):
    return f"/{prefix}/" if prefix else "/"


def esc(s):
    return html.escape(s, quote=True)


def fill(s, c, prefix, link_text):
    link = f'<a href="{base(prefix)}privacy/">{link_text}</a>'
    return s.replace("{privacy}", link).replace("{email}", EMAIL)


# First visit to an English page: send the visitor to their browser language once.
# A language picked in the menu is remembered and always wins.
DETECT = """<script>
(function(){try{
if(localStorage.getItem('capa-lang'))return;
var have=%s,langs=navigator.languages||[navigator.language||'en'];
for(var i=0;i<langs.length;i++){
  var l=(langs[i]||'').toLowerCase(),p=l.split('-')[0],hit=null;
  if(p==='en')return;
  if(p==='zh')hit=/hant|-tw|-hk|-mo/.test(l)?'zh-hant':'zh-hans';
  else if(p==='pt')hit='pt-br';
  else if(have.indexOf(p)>=0)hit=p;
  if(hit){location.replace('/'+hit+location.pathname+location.search+location.hash);return;}
}}catch(e){}})();
</script>"""


def page(mod, tag, prefix, locale, slug, title, desc, body, robots=None):
    c = C[mod]
    url = f"{DOMAIN}{base(prefix)}{slug}"
    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{t}" href="{DOMAIN}{base(p)}{slug}">' for _, t, p, _ in LANGS
    ) + f'\n<link rel="alternate" hreflang="x-default" href="{DOMAIN}/{slug}">'
    nav = "\n".join(
        f'      <a href="{base(prefix)}{s}"' + (' aria-current="page"' if s == slug else "") + f">{label}</a>"
        for s, label in zip(PAGES, c["nav"])
    )
    menu = "\n".join(
        f'        <li><a href="{base(p)}{slug}" hreflang="{t}" lang="{t}" data-lang="{p or "en"}"'
        + (' aria-current="true"' if m == mod else "") + f">{C[m]['language']}</a></li>"
        for m, t, p, _ in LANGS
    )
    footer_links = " ".join(f'<a href="{base(prefix)}{s}">{label}</a>' for s, label in zip(PAGES, c["nav"]))
    detect = DETECT % json.dumps([p for _, _, p, _ in LANGS if p]) if mod == "en" and slug != "404" else ""
    head_links = "" if slug == "404" else f'<link rel="canonical" href="{url}">\n{alternates}\n'
    robots_tag = f'<meta name="robots" content="{robots}">\n' if robots else ""
    return f"""<!doctype html>
<html lang="{tag}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{detect}
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots_tag}{head_links}<meta name="theme-color" content="#FCF3E9" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#1C1C1B" media="(prefers-color-scheme: dark)">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/styles.css">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(c['name'])}">
<meta property="og:locale" content="{locale}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{DOMAIN}/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
</head>
<body>
<a class="skip" href="#main">{c['skip']}</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{base(prefix)}"><img src="/assets/icon-512.png" alt="" width="32" height="32"><span>{c['name']}</span></a>
    <details class="lang-menu">
      <summary aria-label="{esc(c['lang_label'])}: {esc(c['language'])}"><svg width="16" height="16" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></svg><span>{c['language']}</span></summary>
      <ul>
{menu}
      </ul>
    </details>
    <nav class="nav">
{nav}
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <span>{c['footer']}</span>
    <nav>{footer_links} <a href="mailto:{EMAIL}">{EMAIL}</a></nav>
  </div>
</footer>
<script>
document.querySelectorAll('.lang-menu a[data-lang]').forEach(function(a){{a.addEventListener('click',function(){{try{{localStorage.setItem('capa-lang',a.dataset.lang)}}catch(e){{}}}})}});
document.addEventListener('click',function(e){{var d=document.querySelector('.lang-menu');if(d&&d.open&&!d.contains(e.target))d.open=false}});
document.addEventListener('keydown',function(e){{var d=document.querySelector('.lang-menu');if(e.key==='Escape'&&d&&d.open){{d.open=false;d.querySelector('summary').focus()}}}});
</script>
</body>
</html>
"""


def phones(c):
    a = [esc(x) for x in c["home"]["alts"]]
    return f"""      <div class="phones">
        <figure class="phone"><img class="shot-light" src="/assets/screens/light-home.jpg" width="603" height="1311" fetchpriority="high" alt="{a[0]}"><img class="shot-dark" src="/assets/screens/dark-home.jpg" width="603" height="1311" alt="{a[0]}"></figure>
        <figure class="phone"><img class="shot-light" src="/assets/screens/light-result.jpg" width="603" height="1311" alt="{a[1]}"><img class="shot-dark" src="/assets/screens/dark-result.jpg" width="603" height="1311" alt="{a[1]}"></figure>
      </div>"""


def home(mod, tag, prefix):
    c = C[mod]
    h = c["home"]
    kinds = "\n".join(f'        <div class="kind"><h3>{k}</h3><p>{v}</p></div>' for k, v in h["kinds"])
    steps = "\n".join(f"        <li><h3>{k}</h3><p>{v}</p></li>" for k, v in h["steps"])
    facts = "\n".join(f"        <p><strong>{k}</strong>{fill(v, c, prefix, h['privacy_link'])}</p>" for k, v in h["fact_items"])
    ld = json.dumps({
        "@context": "https://schema.org", "@type": "MobileApplication", "name": "Capa: AI Photo Studio",
        "alternateName": c["name"], "url": f"{DOMAIN}{base(prefix)}", "image": f"{DOMAIN}/assets/icon-512.png",
        "description": h["desc"], "operatingSystem": "iOS", "applicationCategory": "PhotographyApplication",
        "inLanguage": tag, "publisher": {"@type": "Organization", "name": "Sablers", "email": EMAIL},
    }, ensure_ascii=False)
    return f"""  <script type="application/ld+json">{ld}</script>
  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap">
      <div>
        <span class="eyebrow">{h['eyebrow']}</span>
        <h1 id="hero-title">{h['h1']}</h1>
        <p class="lead">{h['lead']}</p>
        <div class="cta-row">
          <a class="btn btn-primary" href="{base(prefix)}support/#beta">{h['cta'][0]}</a>
          <a class="btn btn-ghost" href="#what">{h['cta'][1]}</a>
        </div>
        <p class="note">{h['note']}</p>
      </div>
{phones(c)}
    </div>
  </section>

  <section class="section" id="what" aria-labelledby="what-title">
    <div class="wrap">
      <div class="section-head">
        <span class="eyebrow">{h['what'][0]}</span>
        <h2 id="what-title">{h['what'][1]}</h2>
        <p>{h['what'][2]}</p>
      </div>
      <div class="kinds">
{kinds}
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="how-title">
    <div class="wrap">
      <div class="section-head"><span class="eyebrow">{h['how'][0]}</span><h2 id="how-title">{h['how'][1]}</h2></div>
      <ol class="steps">
{steps}
      </ol>
    </div>
  </section>

  <section class="section" aria-labelledby="facts-title">
    <div class="wrap">
      <div class="section-head"><span class="eyebrow">{h['facts'][0]}</span><h2 id="facts-title">{h['facts'][1]}</h2></div>
      <div class="facts">
{facts}
      </div>
    </div>
  </section>"""


def support(mod, prefix):
    c = C[mod]
    s = c["support"]
    faq = "\n".join(
        f"        <details><summary>{q}</summary><p>{fill(a, c, prefix, s['privacy_link'])}</p></details>" for q, a in s["faq"]
    )
    return f"""  <section class="doc">
    <div class="wrap">
      <h1>{s['h1']}</h1>
      <p class="meta">{s['meta']}</p>
      <div class="contact">
        <p><strong>{s['email']}</strong> <a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <p>{s['email_note']}</p>
      </div>
      <h2 id="beta">{s['beta'][0]}</h2>
      <p>{s['beta'][1]}</p>
      <h2>{s['faq_h']}</h2>
      <div class="faq">
{faq}
      </div>
    </div>
  </section>"""


def block(text):
    """A legal section body: plain text, a leading list, or text with a list inside."""
    text = text.replace("{email}", EMAIL)
    if text.startswith("<ul"):
        return text
    if "<ul>" in text:
        before, rest = text.split("<ul>", 1)
        items, after = rest.split("</ul>", 1)
        return f"<p>{before}</p><ul>{items}</ul>" + (f"<p>{after}</p>" if after.strip() else "")
    return f"<p>{text}</p>"


def legal(mod, key):
    c = C[mod]
    d = c[key]
    out = [f"      <h1>{d['h1']}</h1>", f"      <p class=\"meta\">{c['updated']}{SEP.get(mod, ': ')}{c['date']}</p>", f"      <p>{d['intro']}</p>"]
    if "table" in d:
        head, *rows = d["table"]
        ths = "".join(f'<th scope="col">{x}</th>' for x in head)
        trs = "\n".join("          <tr>" + "".join(f"<td>{x}</td>" for x in r) + "</tr>" for r in rows)
        out.append(f"""      <h2>{d['table_h']}</h2>
      <div class="table-wrap"><table>
        <thead><tr>{ths}</tr></thead>
        <tbody>
{trs}
        </tbody>
      </table></div>
      <p>{d['after_table']}</p>""")
    for h, b in d["sections"]:
        out.append(f"      <h2>{h}</h2>\n      {block(b)}")
    return '  <section class="doc">\n    <div class="wrap">\n' + "\n".join(out) + "\n    </div>\n  </section>"


def write(rel, text):
    path = ROOT / rel / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


for mod, tag, prefix, locale in LANGS:
    c = C[mod]
    d = f"{prefix}/" if prefix else ""
    write(d, page(mod, tag, prefix, locale, "", c["home"]["title"], c["home"]["desc"], home(mod, tag, prefix)))
    write(d + "support", page(mod, tag, prefix, locale, "support/", c["support"]["title"], c["support"]["desc"], support(mod, prefix)))
    write(d + "privacy", page(mod, tag, prefix, locale, "privacy/", c["privacy"]["title"], c["privacy"]["desc"], legal(mod, "privacy")))
    write(d + "terms", page(mod, tag, prefix, locale, "terms/", c["terms"]["title"], c["terms"]["desc"], legal(mod, "terms")))

# Invite links from the app: /invite/?code=ABC123 (English; the language detector forwards to
# /ko/invite/?code=… etc.). The code is read in the browser; nothing is sent anywhere.
APP_STORE_URL = None  # set once Capa is on the App Store; until then "Get Capa" opens the beta page
INVITE = {
    "en": ("You're invited to Capa", "Your friend invited you to Capa, the AI photo studio you just chat with. Join with this code and make your first photo: you both get 50 credits.", "Invite code", "Copy code", "Copied!", "Open in Capa", "Get Capa", ["Get Capa on your iPhone.", "Open the invite in Capa, or paste the code in Profile › Invite friends.", "Make your first photo: 50 credits each."], "This invite link has no code. Ask your friend to send it again."),
    "ko": ("Capa에 초대받았어요", "친구가 대화만 하면 사진을 만들어 주는 AI 사진 스튜디오 Capa에 초대했어요. 이 코드로 시작해서 첫 사진을 만들면 둘 다 50 크레딧을 받아요.", "초대 코드", "코드 복사", "복사했어요!", "Capa에서 열기", "Capa 받기", ["iPhone에 Capa를 설치해요.", "Capa에서 초대를 열거나, 프로필 › 친구 초대에 코드를 붙여 넣어요.", "첫 사진을 만들면 둘 다 50 크레딧."], "초대 코드가 없는 링크예요. 친구에게 다시 보내 달라고 해 주세요."),
    "ja": ("Capaに招待されました", "友だちが、話すだけで写真を作れるAIフォトスタジオCapaに招待してくれました。このコードで始めて初めての写真を作ると、2人とも50クレジットもらえます。", "招待コード", "コードをコピー", "コピーしました！", "Capaで開く", "Capaを入手", ["iPhoneにCapaを入れます。", "Capaで招待を開くか、プロフィール › 友だちを招待 にコードを貼り付けます。", "初めての写真を作ると2人とも50クレジット。"], "このリンクには招待コードがありません。友だちにもう一度送ってもらってください。"),
    "zh_hans": ("你被邀请使用 Capa", "好友邀请你使用 Capa：一个聊聊天就能做照片的 AI 照相馆。用这个邀请码加入并做出第一张照片，你们各得 50 点数。", "邀请码", "复制邀请码", "已复制！", "在 Capa 中打开", "获取 Capa", ["在 iPhone 上安装 Capa。", "在 Capa 中打开邀请，或在 个人 › 邀请好友 粘贴邀请码。", "做出第一张照片，各得 50 点数。"], "这个链接没有邀请码，请让好友再发一次。"),
    "zh_hant": ("你受邀使用 Capa", "好友邀請你使用 Capa：聊聊天就能做照片的 AI 照相館。用這個邀請碼加入並做出第一張照片，你們各得 50 點數。", "邀請碼", "複製邀請碼", "已複製！", "在 Capa 中開啟", "取得 Capa", ["在 iPhone 上安裝 Capa。", "在 Capa 中開啟邀請，或在 個人 › 邀請好友 貼上邀請碼。", "做出第一張照片，各得 50 點數。"], "這個連結沒有邀請碼，請好友再傳一次。"),
    "es": ("Te invitaron a Capa", "Un amigo te invitó a Capa, el estudio de fotos con IA con el que solo charlas. Únete con este código y haz tu primera foto: ambos reciben 50 créditos.", "Código de invitación", "Copiar código", "¡Copiado!", "Abrir en Capa", "Obtener Capa", ["Instala Capa en tu iPhone.", "Abre la invitación en Capa o pega el código en Perfil › Invitar amigos.", "Haz tu primera foto: 50 créditos cada uno."], "Este enlace no tiene código. Pide a tu amigo que lo envíe de nuevo."),
    "fr": ("Vous êtes invité sur Capa", "Un ami vous invite sur Capa, le studio photo IA avec qui il suffit de discuter. Rejoignez-le avec ce code et faites votre première photo : vous recevez chacun 50 crédits.", "Code d'invitation", "Copier le code", "Copié !", "Ouvrir dans Capa", "Obtenir Capa", ["Installez Capa sur votre iPhone.", "Ouvrez l'invitation dans Capa, ou collez le code dans Profil › Inviter des amis.", "Faites votre première photo : 50 crédits chacun."], "Ce lien n'a pas de code. Demandez à votre ami de le renvoyer."),
    "de": ("Du bist zu Capa eingeladen", "Ein Freund lädt dich zu Capa ein, dem KI-Fotostudio, mit dem du einfach chattest. Starte mit diesem Code und mach dein erstes Foto: Ihr bekommt beide 50 Credits.", "Einladungscode", "Code kopieren", "Kopiert!", "In Capa öffnen", "Capa holen", ["Installiere Capa auf deinem iPhone.", "Öffne die Einladung in Capa oder füge den Code unter Profil › Freunde einladen ein.", "Mach dein erstes Foto: je 50 Credits."], "Dieser Link hat keinen Code. Bitte deinen Freund, ihn noch einmal zu schicken."),
    "pt_br": ("Você foi convidado para o Capa", "Um amigo convidou você para o Capa, o estúdio de fotos com IA em que você só conversa. Entre com este código e faça sua primeira foto: vocês dois ganham 50 créditos.", "Código de convite", "Copiar código", "Copiado!", "Abrir no Capa", "Baixar o Capa", ["Instale o Capa no seu iPhone.", "Abra o convite no Capa ou cole o código em Perfil › Convidar amigos.", "Faça a primeira foto: 50 créditos para cada um."], "Este link não tem código. Peça ao seu amigo para enviar de novo."),
}


def invite(mod, prefix):
    title, lead, code, copy, copied, open_, get, steps, missing = INVITE[mod]
    get_url = APP_STORE_URL or f"{base(prefix)}support/"
    lis = "".join(f"<li>{esc(t)}</li>" for t in steps)
    return f"""  <section class="doc invite" aria-labelledby="invite-title">
    <div class="wrap">
      <img src="/assets/icon-512.png" alt="" width="72" height="72" class="invite-icon">
      <h1 id="invite-title">{esc(title)}</h1>
      <p class="lead">{esc(lead)}</p>
      <div class="invite-code" id="invite-box">
        <span class="invite-label">{esc(code)}</span>
        <strong id="invite-code">——————</strong>
        <button class="btn btn-ghost" type="button" id="invite-copy">{esc(copy)}</button>
      </div>
      <p class="note" id="invite-missing" hidden>{esc(missing)}</p>
      <div class="cta-row">
        <a class="btn btn-primary" id="invite-open" href="capa://invite">{esc(open_)}</a>
        <a class="btn btn-ghost" id="invite-get" href="{get_url}">{esc(get)}</a>
      </div>
      <ol class="invite-steps">{lis}</ol>
    </div>
  </section>
  <script>
  (function () {{
    var copy = {json.dumps(copy, ensure_ascii=False)}, copied = {json.dumps(copied, ensure_ascii=False)};
    var code = (new URLSearchParams(location.search).get("code") || "").toUpperCase().replace(/[^A-Z0-9]/g, "").slice(0, 12);
    if (!code) {{
      document.getElementById("invite-box").hidden = true;
      document.getElementById("invite-open").hidden = true;
      document.getElementById("invite-missing").hidden = false;
      return;
    }}
    document.getElementById("invite-code").textContent = code;
    document.getElementById("invite-open").href = "capa://invite?code=" + encodeURIComponent(code);
    // Switching language keeps the code.
    document.querySelectorAll(".lang-menu a[data-lang]").forEach(function (a) {{ a.href += location.search; }});
    var btn = document.getElementById("invite-copy");
    function put() {{ return navigator.clipboard ? navigator.clipboard.writeText(code) : Promise.reject(); }}
    btn.addEventListener("click", function () {{
      put().then(function () {{ btn.textContent = copied; setTimeout(function () {{ btn.textContent = copy; }}, 1600); }}, function () {{}});
    }});
    // Copy the code before leaving for the store, so it can be pasted in the app.
    document.getElementById("invite-get").addEventListener("click", function () {{ put().catch(function () {{}}); }});
  }})();
  </script>"""


for mod, tag, prefix, locale in LANGS:
    d = f"{prefix}/" if prefix else ""
    title, lead = INVITE[mod][0], INVITE[mod][1]
    write(d + "invite", page(mod, tag, prefix, locale, "invite/", f"{title} · Capa", lead, invite(mod, prefix), robots="noindex"))

# One 404 page for every language: GitHub Pages serves /404.html for every miss.
nf = "\n".join(
    f'      <div lang="{t}"><h2>{C[m]["notfound"][0]}</h2><p>{C[m]["notfound"][1]} <a href="{base(p)}">{C[m]["notfound"][2]}</a></p></div>'
    for m, t, p, _ in LANGS
)
(ROOT / "404.html").write_text(
    page("en", "en", "", "en_US", "404", "Page not found · Capa", "Page not found.",
         f'  <section class="doc notfound">\n    <div class="wrap">\n{nf}\n    </div>\n  </section>', robots="noindex"),
    encoding="utf-8",
)

urls = []
for slug in PAGES:
    alts = "".join(f'<xhtml:link rel="alternate" hreflang="{t}" href="{DOMAIN}{base(p)}{slug}"/>' for _, t, p, _ in LANGS)
    for _, _, prefix, _ in LANGS:
        urls.append(f"  <url><loc>{DOMAIN}{base(prefix)}{slug}</loc>{alts}</url>")
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
(ROOT / "CNAME").write_text("www.heycapa.com\n", encoding="utf-8")
print("built", len(urls), "pages in", len(LANGS), "languages")
