#!/usr/bin/env python3
"""Generates site/**/index.html (English at /, Korean at /ko/). Run: python3 tools/build.py"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "site"
DOMAIN = "https://www.heycapa.com"
EMAIL = "support@sablers.com"
UPDATED = {"en": "December 15, 2026", "ko": "2026년 12월 15일"}

T = {
    "en": {
        "lang": "en", "prefix": "", "other": "/ko", "other_label": "한국어", "locale": "en_US",
        "nav": ["About", "Support", "Privacy", "Terms"],
        "skip": "Skip to content",
        "footer": "© 2026 Sablers. Capa is made by Sablers.",
        "updated": "Last updated",
    },
    "ko": {
        "lang": "ko", "prefix": "/ko", "other": "", "other_label": "English", "locale": "ko_KR",
        "nav": ["소개", "지원", "개인정보", "약관"],
        "skip": "본문으로 건너뛰기",
        "footer": "© 2026 Sablers. Capa는 Sablers가 만듭니다.",
        "updated": "최종 수정",
    },
}

PAGES = ["", "support/", "privacy/", "terms/"]


def page(lang, slug, title, desc, body):
    t = T[lang]
    p = t["prefix"]
    url = f"{DOMAIN}{p}/{slug}"
    alt_en = f"{DOMAIN}/{slug}"
    alt_ko = f"{DOMAIN}/ko/{slug}"
    nav = "\n".join(
        f'      <a href="{p}/{s}"{" aria-current=\"page\"" if s == slug else ""}>{label}</a>'
        for s, label in zip(PAGES, t["nav"])
    )
    other = f'{t["other"]}/{slug}'
    footer_links = " ".join(f'<a href="{p}/{s}">{label}</a>' for s, label in zip(PAGES, t["nav"]))
    return f"""<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="ko" href="{alt_ko}">
<link rel="alternate" hreflang="x-default" href="{alt_en}">
<meta name="theme-color" content="#FCF3E9" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#1C1C1B" media="(prefers-color-scheme: dark)">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/styles.css">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Capa">
<meta property="og:locale" content="{t['locale']}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{DOMAIN}/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
</head>
<body>
<a class="skip" href="#main">{t['skip']}</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{p}/" aria-label="Capa"><img src="/assets/icon-512.png" alt="" width="32" height="32"><span>Capa</span></a>
    <nav class="nav" aria-label="Menu">
{nav}
      <a class="lang" href="{other}" hreflang="{'ko' if lang == 'en' else 'en'}" lang="{'ko' if lang == 'en' else 'en'}">{t['other_label']}</a>
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <span>{t['footer']}</span>
    <nav aria-label="Footer">{footer_links} <a href="mailto:{EMAIL}">{EMAIL}</a></nav>
  </div>
</footer>
</body>
</html>
"""


def phones(lang):
    a = ("Chat with Capa: pick profile photo, upscale, art style or pet photo", "Two finished passport photos with download buttons") if lang == "en" else \
        ("카파와의 대화 화면: 프로필 사진, 화질 개선, 아트 스타일, 반려동물 사진 중에서 고르기", "완성된 여권 사진 두 장과 다운로드 버튼")
    return f"""      <div class="phones">
        <figure class="phone"><img class="shot-light" src="/assets/screens/light-home.jpg" width="603" height="1311" fetchpriority="high" alt="{a[0]}"><img class="shot-dark" src="/assets/screens/dark-home.jpg" width="603" height="1311" alt="{a[0]}"></figure>
        <figure class="phone"><img class="shot-light" src="/assets/screens/light-result.jpg" width="603" height="1311" alt="{a[1]}"><img class="shot-dark" src="/assets/screens/dark-result.jpg" width="603" height="1311" alt="{a[1]}"></figure>
      </div>"""


HOME = {
    "en": ("Capa: AI Photo Studio · ID, profile and pet photos by chat",
           "Capa is a black seal with a camera. Tell it what you need and it makes ID and passport photos, profile headshots and pet portraits from your own photos.",
           lambda: f"""  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap">
      <div>
        <span class="eyebrow">Capa: AI Photo Studio · iPhone</span>
        <h1 id="hero-title">Just tell Capa<br>what photo you need</h1>
        <p class="lead">Capa is a little black seal with a camera. Chat with it, send a photo or two, and it makes ID and passport photos, profile headshots and pet portraits for you.</p>
        <div class="cta-row">
          <a class="btn btn-primary" href="/support/">Join the beta</a>
          <a class="btn btn-ghost" href="#what">What it makes</a>
        </div>
        <p class="note">Now in TestFlight beta. Coming to the App Store soon.</p>
      </div>
{phones('en')}
    </div>
  </section>

  <section class="section" id="what" aria-labelledby="what-title">
    <div class="wrap">
      <div class="section-head">
        <span class="eyebrow">What Capa makes</span>
        <h2 id="what-title">One conversation, every kind of photo</h2>
        <p>No menus to learn. Say it the way you would to a photographer.</p>
      </div>
      <div class="kinds">
        <div class="kind"><h3>ID &amp; passport photos</h3><p>Sized for the country and document you choose, on a clean background.</p></div>
        <div class="kind"><h3>Profile photos</h3><p>Headshots for LinkedIn, résumés and social profiles that still look like you.</p></div>
        <div class="kind"><h3>Pet photos</h3><p>Portraits of your pet, or you and your pet together in one scene.</p></div>
        <div class="kind"><h3>Retouch &amp; upscale</h3><p>Sharpen, restore and enlarge photos you already have.</p></div>
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="how-title">
    <div class="wrap">
      <div class="section-head"><span class="eyebrow">How it works</span><h2 id="how-title">Three steps</h2></div>
      <ol class="steps">
        <li><h3>Tell Capa</h3><p>Pick a suggestion or type what you want, like “passport photo for Korea”.</p></li>
        <li><h3>Add your photo</h3><p>Take a selfie or choose from your library. You can send several at once.</p></li>
        <li><h3>Save the ones you like</h3><p>Results land in the chat and in your Library, sorted by date and by job.</p></li>
      </ol>
    </div>
  </section>

  <section class="section" aria-labelledby="facts-title">
    <div class="wrap">
      <div class="section-head"><span class="eyebrow">Good to know</span><h2 id="facts-title">Simple credits, careful with your photos</h2></div>
      <div class="facts">
        <p><strong>Credits</strong>One credit makes one set of photos. Subscribers get credits every period, and you can also buy credit packs on their own.</p>
        <p><strong>No account needed</strong>Capa works without sign-up. Your chat and library stay on your iPhone.</p>
        <p><strong>Photos are deleted on a timer</strong>Uploaded photos are removed from our server after 7 days, and results after 30 days. <a href="/privacy/">Privacy policy</a></p>
      </div>
    </div>
  </section>"""),
    "ko": ("Capa: AI 사진관 · 대화로 만드는 증명·프로필·반려동물 사진",
           "카메라를 든 검은 물범 카파에게 말만 하면, 내 사진으로 증명·여권 사진, 프로필 사진, 반려동물 사진을 만들어 드려요.",
           lambda: f"""  <section class="hero" aria-labelledby="hero-title">
    <div class="wrap">
      <div>
        <span class="eyebrow">Capa: AI Photo Studio · iPhone</span>
        <h1 id="hero-title">필요한 사진,<br>카파에게 말만 하세요</h1>
        <p class="lead">카파는 카메라를 든 작은 검은 물범이에요. 대화하면서 사진 한두 장만 보내면 증명·여권 사진, 프로필 사진, 반려동물 사진을 만들어 드려요.</p>
        <div class="cta-row">
          <a class="btn btn-primary" href="/ko/support/">베타 참여하기</a>
          <a class="btn btn-ghost" href="#what">만들 수 있는 사진</a>
        </div>
        <p class="note">지금은 TestFlight 베타 중이에요. 곧 App Store에 나와요.</p>
      </div>
{phones('ko')}
    </div>
  </section>

  <section class="section" id="what" aria-labelledby="what-title">
    <div class="wrap">
      <div class="section-head">
        <span class="eyebrow">카파가 만드는 사진</span>
        <h2 id="what-title">대화 하나로 모든 사진을</h2>
        <p>메뉴를 익힐 필요 없어요. 사진관에서 말하듯 말하면 돼요.</p>
      </div>
      <div class="kinds">
        <div class="kind"><h3>증명·여권 사진</h3><p>고른 나라와 서류 규격에 맞춰 깔끔한 배경으로 만들어요.</p></div>
        <div class="kind"><h3>프로필 사진</h3><p>링크드인, 이력서, SNS용 사진. 나다운 얼굴 그대로요.</p></div>
        <div class="kind"><h3>반려동물 사진</h3><p>우리 아이 단독 사진, 또는 나와 함께 있는 한 장면.</p></div>
        <div class="kind"><h3>보정·화질 개선</h3><p>갖고 있는 사진을 선명하게 복원하고 크게 키워요.</p></div>
      </div>
    </div>
  </section>

  <section class="section" aria-labelledby="how-title">
    <div class="wrap">
      <div class="section-head"><span class="eyebrow">사용 방법</span><h2 id="how-title">세 단계면 끝</h2></div>
      <ol class="steps">
        <li><h3>카파에게 말하기</h3><p>추천을 누르거나 “한국 여권 사진”처럼 원하는 걸 적어요.</p></li>
        <li><h3>사진 보내기</h3><p>셀카를 찍거나 앨범에서 골라요. 여러 장을 한 번에 보낼 수 있어요.</p></li>
        <li><h3>마음에 드는 사진 저장</h3><p>결과는 대화와 라이브러리에 날짜별·작업별로 모여요.</p></li>
      </ol>
    </div>
  </section>

  <section class="section" aria-labelledby="facts-title">
    <div class="wrap">
      <div class="section-head"><span class="eyebrow">알아 두면 좋아요</span><h2 id="facts-title">간단한 크레딧, 조심스러운 사진 관리</h2></div>
      <div class="facts">
        <p><strong>크레딧</strong>1크레딧으로 사진 한 세트를 만들어요. 구독하면 기간마다 크레딧을 받고, 크레딧만 따로 살 수도 있어요.</p>
        <p><strong>가입 없이</strong>회원가입 없이 쓸 수 있어요. 대화와 라이브러리는 내 iPhone에 저장돼요.</p>
        <p><strong>사진은 기한이 되면 삭제</strong>올린 원본은 7일, 결과물은 30일이 지나면 서버에서 지워져요. <a href="/ko/privacy/">개인정보 처리방침</a></p>
      </div>
    </div>
  </section>"""),
}

SUPPORT = {
    "en": ("Support · Capa", "Get help with Capa: AI Photo Studio, join the TestFlight beta, or contact us.", f"""  <section class="doc">
    <div class="wrap">
      <h1>Support</h1>
      <p class="meta">We usually reply within two business days.</p>
      <div class="contact">
        <p><strong>Email</strong> <a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <p>Please include your iPhone model, iOS version and the app version (Profile → bottom of the screen). If a photo came out wrong, tell us which kind of photo you asked for.</p>
      </div>
      <h2>Join the beta</h2>
      <p>Capa is in TestFlight beta. Email us with the Apple ID email you use for TestFlight and we will send an invite.</p>
      <h2>Questions</h2>
      <div class="faq">
        <details><summary>How do credits work?</summary><p>Each finished set of photos uses one credit, however many photos are in the set. A failed generation does not use a credit. Subscribers get credits every period, and credit packs can be bought on their own. Prices will be shown in the app before launch.</p></details>
        <details><summary>Will my ID photo be accepted?</summary><p>Capa follows the size and background rules of the document you choose, but each office makes the final decision. Check the official requirements before you submit.</p></details>
        <details><summary>Where are my photos stored?</summary><p>Your chat and Library are saved on your iPhone. The photos you send for a job are kept on our server for up to 7 days, and results for up to 30 days, then deleted automatically. See the <a href="/privacy/">privacy policy</a>.</p></details>
        <details><summary>How do I delete my data?</summary><p>In the app, go to Profile and reset your chat and Library. Deleting the app removes everything on your iPhone. To have server copies deleted sooner, email us.</p></details>
        <details><summary>How do I cancel a subscription or get a refund?</summary><p>Subscriptions are billed by Apple. Cancel in iPhone Settings → your name → Subscriptions. Refunds are requested from Apple at reportaproblem.apple.com.</p></details>
        <details><summary>Restore purchases on a new iPhone</summary><p>Open Profile and tap Restore purchases while signed in with the same Apple ID.</p></details>
      </div>
    </div>
  </section>"""),
    "ko": ("지원 · Capa", "Capa: AI Photo Studio 도움말, TestFlight 베타 참여, 문의하기.", f"""  <section class="doc">
    <div class="wrap">
      <h1>지원</h1>
      <p class="meta">보통 영업일 기준 2일 안에 답장드려요.</p>
      <div class="contact">
        <p><strong>이메일</strong> <a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <p>iPhone 모델, iOS 버전, 앱 버전(프로필 화면 맨 아래)을 함께 적어 주세요. 사진이 이상하게 나왔다면 어떤 사진을 요청했는지도 알려 주세요.</p>
      </div>
      <h2>베타 참여</h2>
      <p>Capa는 TestFlight 베타 중이에요. TestFlight에 쓰는 Apple ID 이메일을 보내 주시면 초대해 드려요.</p>
      <h2>자주 묻는 질문</h2>
      <div class="faq">
        <details><summary>크레딧은 어떻게 쓰이나요?</summary><p>사진 한 세트가 완성될 때 1크레딧이 쓰여요. 세트 안의 장수와는 상관없고, 생성에 실패하면 차감되지 않아요. 구독하면 기간마다 크레딧을 받고, 크레딧 팩만 따로 살 수도 있어요. 가격은 출시 전에 앱에서 안내할게요.</p></details>
        <details><summary>증명사진이 서류에 통과되나요?</summary><p>고른 서류의 크기와 배경 규칙을 따르지만, 최종 판단은 각 기관이 해요. 제출 전에 공식 요건을 꼭 확인해 주세요.</p></details>
        <details><summary>사진은 어디에 저장되나요?</summary><p>대화와 라이브러리는 내 iPhone에 저장돼요. 작업을 위해 보낸 사진은 서버에 최대 7일, 결과물은 최대 30일 보관된 뒤 자동으로 지워져요. <a href="/ko/privacy/">개인정보 처리방침</a>을 참고하세요.</p></details>
        <details><summary>내 데이터를 지우려면요?</summary><p>앱의 프로필에서 대화와 라이브러리를 초기화할 수 있어요. 앱을 삭제하면 iPhone에 있는 데이터가 모두 지워져요. 서버 사본을 더 빨리 지우고 싶다면 이메일로 알려 주세요.</p></details>
        <details><summary>구독 해지와 환불은요?</summary><p>구독 결제는 Apple이 처리해요. iPhone 설정 → 내 이름 → 구독에서 해지할 수 있고, 환불은 reportaproblem.apple.com에서 Apple에 요청해요.</p></details>
        <details><summary>새 iPhone에서 구매 복원</summary><p>같은 Apple ID로 로그인한 상태에서 프로필 → 구매 복원을 누르세요.</p></details>
      </div>
    </div>
  </section>"""),
}

PRIVACY = {
    "en": ("Privacy Policy · Capa", "How Capa: AI Photo Studio handles your photos and data.", f"""  <section class="doc">
    <div class="wrap">
      <h1>Privacy Policy</h1>
      <p class="meta">{T['en']['updated']}: {UPDATED['en']}</p>
      <p>This policy explains how Sablers (“we”) handles information in <strong>Capa: AI Photo Studio</strong> (“Capa”), our iPhone app. Capa makes photos from the pictures you send, so we have tried to keep as little as possible, for as short a time as possible.</p>

      <h2>What we collect</h2>
      <table>
        <tr><th>Data</th><th>Why</th><th>How long</th></tr>
        <tr><td>Photos you send for a job</td><td>To make the photo you asked for</td><td>Deleted from our server after 7 days</td></tr>
        <tr><td>Generated photos</td><td>So you can download them</td><td>Deleted from our server after 30 days</td></tr>
        <tr><td>Chat messages you type</td><td>To understand your request and reply</td><td>Not stored on our server after the reply</td></tr>
        <tr><td>A random device ID made by the app</td><td>To keep your credit balance and stop abuse</td><td>While you use Capa</td></tr>
        <tr><td>Credit balance and job records</td><td>To charge credits correctly</td><td>While you use Capa</td></tr>
      </table>
      <p>We do not ask for your name, email or phone number to use the app. We remove location and other EXIF metadata from photos when they are uploaded. We do not use advertising trackers and we do not sell your data.</p>

      <h2>On your iPhone</h2>
      <p>Your conversation, Library and saved photos are stored on your device. You can reset them in Profile, and deleting the app removes them. Capa asks for camera and photo library access only so you can take or pick photos, and to save results when you tap download.</p>

      <h2>AI processing</h2>
      <p>To create images and understand your messages, the photos and text you send are processed by AI service providers acting on our behalf, currently OpenAI. They process the data only to return a result to us, under their API terms, which do not allow them to use API data to train their models by default.</p>

      <h2>Purchases</h2>
      <p>Subscriptions and credit packs are handled by Apple through the App Store. We do not receive your payment card details. We receive a record that a purchase happened so we can add credits.</p>

      <h2>Where data is processed</h2>
      <p>Our server runs on infrastructure we operate. AI providers may process data in other countries, including the United States.</p>

      <h2>Your choices</h2>
      <ul>
        <li>Reset your chat and Library in the app at any time.</li>
        <li>Ask us to delete server copies early, or ask what we hold, by emailing <a href="mailto:{EMAIL}">{EMAIL}</a> with the device ID shown in the app’s developer info, or a description of the job.</li>
        <li>Depending on where you live, you may have rights to access, correct or delete your data, or to complain to a data protection authority.</li>
      </ul>

      <h2>Children</h2>
      <p>Capa is not directed at children under 13 (or the minimum age in your country). Please do not upload photos of other people without their permission.</p>

      <h2>Changes</h2>
      <p>If we change this policy we will update the date above, and tell you in the app for important changes.</p>

      <h2>Contact</h2>
      <p>Sablers · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
  </section>"""),
    "ko": ("개인정보 처리방침 · Capa", "Capa: AI Photo Studio가 사진과 데이터를 다루는 방법.", f"""  <section class="doc">
    <div class="wrap">
      <h1>개인정보 처리방침</h1>
      <p class="meta">{T['ko']['updated']}: {UPDATED['ko']}</p>
      <p>이 방침은 Sablers(이하 “회사”)가 iPhone 앱 <strong>Capa: AI Photo Studio</strong>(이하 “Capa”)에서 정보를 어떻게 다루는지 설명합니다. Capa는 보내 주신 사진으로 새 사진을 만들기 때문에, 가능한 한 적게, 가능한 한 짧게 보관하도록 만들었습니다.</p>

      <h2>수집하는 정보</h2>
      <table>
        <tr><th>항목</th><th>목적</th><th>보관 기간</th></tr>
        <tr><td>작업을 위해 보낸 사진</td><td>요청한 사진 생성</td><td>7일 후 서버에서 삭제</td></tr>
        <tr><td>생성된 사진</td><td>다운로드 제공</td><td>30일 후 서버에서 삭제</td></tr>
        <tr><td>입력한 대화 메시지</td><td>요청 이해와 답변</td><td>답변 후 서버에 저장하지 않음</td></tr>
        <tr><td>앱이 만든 임의의 기기 ID</td><td>크레딧 잔액 관리, 부정 사용 방지</td><td>Capa 이용 기간</td></tr>
        <tr><td>크레딧 잔액과 작업 기록</td><td>정확한 크레딧 차감</td><td>Capa 이용 기간</td></tr>
      </table>
      <p>앱을 쓰는 데 이름, 이메일, 전화번호를 받지 않습니다. 사진을 올릴 때 위치 정보 등 EXIF 메타데이터를 지웁니다. 광고 추적 도구를 쓰지 않으며 개인정보를 판매하지 않습니다.</p>

      <h2>내 iPhone에 저장되는 것</h2>
      <p>대화, 라이브러리, 저장한 사진은 기기에 저장됩니다. 프로필에서 초기화할 수 있고, 앱을 삭제하면 함께 지워집니다. 카메라와 사진 보관함 권한은 사진을 찍거나 고를 때, 그리고 다운로드를 눌러 결과를 저장할 때만 사용합니다.</p>

      <h2>AI 처리(처리 위탁 및 국외 이전)</h2>
      <p>이미지를 만들고 메시지를 이해하기 위해, 보내 주신 사진과 글은 회사를 대신해 AI 서비스 제공자(현재 OpenAI, 미국)가 처리합니다. 제공자는 결과를 돌려주기 위해서만 데이터를 처리하며, API 약관상 기본적으로 API 데이터를 모델 학습에 쓰지 않습니다. 데이터는 앱 사용 시 네트워크를 통해 전송됩니다.</p>

      <h2>결제</h2>
      <p>구독과 크레딧 팩 결제는 App Store를 통해 Apple이 처리합니다. 회사는 카드 정보를 받지 않으며, 크레딧 지급을 위해 구매가 이뤄졌다는 기록만 받습니다.</p>

      <h2>이용자의 권리</h2>
      <ul>
        <li>앱에서 언제든 대화와 라이브러리를 초기화할 수 있습니다.</li>
        <li>서버 사본을 기한 전에 지우거나 보관 중인 정보를 확인하고 싶다면 <a href="mailto:{EMAIL}">{EMAIL}</a>로 앱 개발자 정보의 기기 ID나 작업 내용을 알려 주세요.</li>
        <li>관련 법에 따라 열람, 정정, 삭제, 처리 정지를 요구하거나 개인정보 보호 기관에 신고할 수 있습니다.</li>
      </ul>

      <h2>아동</h2>
      <p>Capa는 만 14세 미만 아동을 대상으로 하지 않습니다. 다른 사람의 사진은 본인의 동의 없이 올리지 말아 주세요.</p>

      <h2>변경</h2>
      <p>방침이 바뀌면 위 날짜를 고치고, 중요한 변경은 앱에서 알려 드립니다.</p>

      <h2>문의 (개인정보 보호책임자)</h2>
      <p>Sablers · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
  </section>"""),
}

TERMS = {
    "en": ("Terms of Use · Capa", "Terms of use for Capa: AI Photo Studio.", f"""  <section class="doc">
    <div class="wrap">
      <h1>Terms of Use</h1>
      <p class="meta">{T['en']['updated']}: {UPDATED['en']}</p>
      <p>These terms apply to <strong>Capa: AI Photo Studio</strong>, provided by Sablers. By using Capa you agree to them, together with Apple’s Standard Licensed Application End User License Agreement.</p>
      <h2>Your photos</h2>
      <p>You keep the rights to the photos you send and to the results you create. You give us permission to process them only to provide the service. Only upload photos you have the right to use, and do not upload photos of other people without their consent.</p>
      <h2>Acceptable use</h2>
      <ul>
        <li>No illegal, sexual, hateful or harassing content, and no content involving minors in any harmful way.</li>
        <li>No impersonation, fake identity documents or attempts to deceive officials.</li>
        <li>No attempts to break, overload or reverse-engineer the service.</li>
      </ul>
      <p>We may refuse a request or suspend use that breaks these rules.</p>
      <h2>AI results</h2>
      <p>Results are made by AI and can contain mistakes. ID and passport photos follow the rules of the document you choose, but the issuing office decides whether to accept them. Check results before you use them.</p>
      <h2>Credits and subscriptions</h2>
      <p>Credits are used when a set of photos is finished; failed generations are not charged. Credits have no cash value and cannot be transferred. Subscriptions renew automatically until cancelled in your Apple ID settings. Payments and refunds are handled by Apple under its terms.</p>
      <h2>Service changes</h2>
      <p>Capa is in beta and may change, pause or end. We will try to give notice of major changes in the app.</p>
      <h2>Liability</h2>
      <p>Capa is provided “as is”. To the extent the law allows, Sablers is not liable for indirect or consequential losses arising from use of the service. Nothing here limits rights you have under consumer law.</p>
      <h2>Contact</h2>
      <p>Sablers · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
  </section>"""),
    "ko": ("이용약관 · Capa", "Capa: AI Photo Studio 이용약관.", f"""  <section class="doc">
    <div class="wrap">
      <h1>이용약관</h1>
      <p class="meta">{T['ko']['updated']}: {UPDATED['ko']}</p>
      <p>이 약관은 Sablers가 제공하는 <strong>Capa: AI Photo Studio</strong>에 적용됩니다. Capa를 사용하면 이 약관과 Apple 표준 최종 사용자 사용권 계약(EULA)에 동의한 것으로 봅니다.</p>
      <h2>내 사진</h2>
      <p>보낸 사진과 만든 결과물의 권리는 이용자에게 있습니다. 회사는 서비스 제공을 위해서만 이를 처리합니다. 사용할 권리가 있는 사진만 올려 주시고, 다른 사람의 사진은 본인 동의 없이 올리지 마세요.</p>
      <h2>금지 행위</h2>
      <ul>
        <li>불법, 음란, 혐오, 괴롭힘 콘텐츠와 미성년자에게 해가 되는 콘텐츠</li>
        <li>타인 사칭, 위조 신분증 제작, 공공기관을 속이려는 시도</li>
        <li>서비스를 망가뜨리거나 과부하를 주거나 역설계하려는 시도</li>
      </ul>
      <p>이를 어기는 요청은 거절하거나 이용을 제한할 수 있습니다.</p>
      <h2>AI 결과물</h2>
      <p>결과물은 AI가 만들기 때문에 틀릴 수 있습니다. 증명·여권 사진은 고른 서류 규격을 따르지만, 수락 여부는 발급 기관이 결정합니다. 사용 전에 결과를 확인해 주세요.</p>
      <h2>크레딧과 구독</h2>
      <p>크레딧은 사진 한 세트가 완성될 때 차감되며, 생성에 실패하면 차감되지 않습니다. 크레딧은 현금 가치가 없고 양도할 수 없습니다. 구독은 Apple ID 설정에서 해지하기 전까지 자동 갱신됩니다. 결제와 환불은 Apple의 정책에 따라 Apple이 처리합니다.</p>
      <h2>서비스 변경</h2>
      <p>Capa는 베타 서비스로 바뀌거나 중단될 수 있습니다. 큰 변경은 가능한 한 앱에서 미리 알려 드립니다.</p>
      <h2>책임</h2>
      <p>Capa는 “있는 그대로” 제공됩니다. 법이 허용하는 범위에서 회사는 서비스 이용으로 생긴 간접 손해에 책임지지 않습니다. 소비자 보호 법령상 이용자의 권리는 제한되지 않습니다.</p>
      <h2>문의</h2>
      <p>Sablers · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
    </div>
  </section>"""),
}


def write(rel, html):
    path = ROOT / rel / "index.html" if rel else ROOT / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")


for lang in ("en", "ko"):
    base = "ko/" if lang == "ko" else ""
    title, desc, body = HOME[lang]
    write(base.rstrip("/"), page(lang, "", title, desc, body()))
    for slug, table in (("support/", SUPPORT), ("privacy/", PRIVACY), ("terms/", TERMS)):
        title, desc, body = table[lang]
        write(base + slug.rstrip("/"), page(lang, slug, title, desc, body))

(ROOT / "404.html").write_text(page("en", "404", "Not found · Capa", "Page not found.", """  <section class="doc">
    <div class="wrap">
      <h1>Page not found</h1>
      <p>This page doesn’t exist. <a href="/">Go to Capa home</a> · <a href="/ko/">한국어 홈</a></p>
    </div>
  </section>""").replace(' aria-current="page"', ""), encoding="utf-8")

urls = [f"{DOMAIN}/{p}{s}" for p in ("", "ko/") for s in PAGES]
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
(ROOT / "CNAME").write_text("www.heycapa.com\n", encoding="utf-8")
print("built", len(urls), "pages")
