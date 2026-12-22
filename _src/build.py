#!/usr/bin/env python3
"""Builds every page of the George Family & Cosmetic Dentistry site.

Each file in _src/pages/ holds one page's content. This script wraps it in the
shared head, top bar, header/menu and footer, and writes <name>.html to the
site root. Edit the menu, footer or booking link once here, then run:

    python3 _src/build.py
"""
import re, pathlib, html, json, shutil, datetime
try:
    from PIL import Image
except ImportError:
    Image = None

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / '_src' / 'pages'

BOOK_URL = 'https://scheduling.simplifeye.co/#key=r6CCQQUtxPtsmfjMOGBwVlpk2gepBu9&amp;gaID=null'
PHONE = '615-703-6233'
EMAIL = 'smiles@georgefamilydental.com'

SERVICES = [
    ('sedation-dentistry', 'Sedation Dentistry', 'svc-sedation.webp'),
    ('cosmetic-dentistry', 'Cosmetic Dentistry', 'svc-cosmetic.webp'),
    ('same-day-crowns', 'Same Day Crowns', 'svc-crowns.webp'),
    ('orthodontics', 'Orthodontics', 'svc-ortho.webp'),
    ('in-house-dental-implants', 'In-House Dental Implants', 'svc-implants.webp'),
    ('facial-esthetics-myofascial-pain', 'Facial Esthetics & Myofascial Pain', 'svc-facial.webp'),
    ('restorative-dentistry', 'Restorative Dentistry', 'svc-restorative.webp'),
    ('preventative-dentistry', 'Preventative Dentistry', 'svc-preventative.webp'),
]
ABOUT = [('why-us', 'Why Us'), ('meet-the-team', 'Meet the Team')]
CHEVRON = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4l4 4 4-4"/></svg>'

ICONS = {
    'heart': '<path d="M12 21s-7-4.5-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 5.5-7 10-7 10z"/>',
    'shield': '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6zM8.5 12l2.5 2.5 4.5-5"/>',
    'tech': '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
    'home': '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>',
    'coffee': '<path d="M4 9h13v4a6 6 0 0 1-6 6h-1a6 6 0 0 1-6-6zM17 11h1.5a2.5 2.5 0 0 1 0 5H16M8 2.5v3M12 2.5v3"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'tooth': '<path d="M7 3c-2.5 0-4 2-4 5 0 4 2 5 2.5 9 .3 2.5 1 4 2.2 4 1.6 0 1.5-5 4.3-5s2.7 5 4.3 5c1.2 0 1.9-1.5 2.2-4 .5-4 2.5-5 2.5-9 0-3-1.5-5-4-5-2 0-3 1-5 1S9 3 7 3z"/>',
    'sparkle': '<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
    'check': '<circle cx="12" cy="12" r="9"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    'card': '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M3 10h18M7 15h3"/>',
    'smile': '<circle cx="12" cy="12" r="9"/><path d="M8 14s1.5 2 4 2 4-2 4-2M9 9.5h.01M15 9.5h.01"/>',
    'target': '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    'pin': '<path d="M12 22s7-6.5 7-12a7 7 0 0 0-14 0c0 5.5 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>',
    'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    'leaf': '<path d="M5 19c0-8 5-14 15-15-1 10-7 15-15 15zM5 19l7-7"/>',
    'users': '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6"/>',
    'bolt': '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    'scan': '<path d="M4 8V5a1 1 0 0 1 1-1h3M16 4h3a1 1 0 0 1 1 1v3M20 16v3a1 1 0 0 1-1 1h-3M8 20H5a1 1 0 0 1-1-1v-3M4 12h16"/>',
}


def icon(name):
    return f'<div class="f-icon"><svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg></div>'


def esc(s):
    return html.escape(s, quote=False)


def nav(active):
    def cls(on):
        return ' class="active"' if on else ''
    about_on = active in dict(ABOUT)
    svc_on = active in dict((s, n) for s, n, _ in SERVICES)
    about_links = ''.join(f'<a href="{s}.html"{cls(s == active)}>{n}</a>' for s, n in ABOUT)
    svc_links = ''.join(f'<a href="{s}.html"{cls(s == active)}>{esc(n)}</a>' for s, n, _ in SERVICES)
    return f'''<nav class="main-nav" id="mainNav" aria-label="Main">
      <a href="index.html"{cls(active == 'home')}>Home</a>
      <div class="has-sub"><a href="why-us.html"{cls(about_on)}>About Us</a><button class="sub-toggle" type="button" aria-expanded="false" aria-label="Show About Us pages">{CHEVRON}</button>
        <div class="sub-menu">{about_links}</div></div>
      <div class="has-sub"><a href="index.html#services"{cls(svc_on)}>Treatments</a><button class="sub-toggle" type="button" aria-expanded="false" aria-label="Show treatment pages">{CHEVRON}</button>
        <div class="sub-menu">{svc_links}</div></div>
      <a href="index.html#reviews">Reviews</a>
      <a href="contact.html"{cls(active == 'contact')}>Contact Us</a>
    </nav>'''


def header(active):
    return f'''<!-- ============ TOP BAR ============ -->
<div class="top-bar">
  <p>New Patients <a href="contact.html#contact-form">CLICK HERE</a> to Secure Your Spot This Month!</p>
</div>

<div class="hero-wrap">
<!-- ============ HEADER ============ -->
<header class="site-header over-hero" id="top">
  <div class="container header-inner">
    <a href="index.html" class="logo" aria-label="George Family &amp; Cosmetic Dentistry home">
      <img src="images/logo-white.png" alt="George Family &amp; Cosmetic Dentistry" width="190" height="70">
    </a>
    {nav(active)}
    <a href="tel:{PHONE}" class="header-call">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>
      <span><small>Call us at:</small>{PHONE}</span>
    </a>
    <a href="{BOOK_URL}" class="btn btn-primary header-cta" target="_blank" rel="noopener">Book Online <span class="btn-arrow">↗</span></a>
    <button class="nav-toggle" id="navToggle" aria-label="Open menu" aria-expanded="false"><span></span><span></span><span></span></button>
  </div>
</header>
'''


def footer():
    svc = ''.join(f'<li><a href="{s}.html">{esc(n)}</a></li>' for s, n, _ in SERVICES)
    return f'''<!-- ============ FOOTER ============ -->
<footer class="site-footer">
  <span class="sparkle s9"></span>
  <div class="container footer-grid">
    <div class="footer-about">
      <a href="index.html" class="footer-logo"><img src="images/logo-footer.png" alt="George Family &amp; Cosmetic Dentistry" width="150" height="133"></a>
      <p>601 Brandywine Ct<br>Old Hickory, TN 37138</p>
      <p><a href="mailto:{EMAIL}">{EMAIL}</a><br><a href="tel:{PHONE}">{PHONE}</a></p>
      <p class="footer-social"><a href="https://www.facebook.com/GeorgeFamilyandCosmeticDentistry" target="_blank" rel="noopener">Facebook</a> · <a href="https://www.instagram.com/georgefamilydental/" target="_blank" rel="noopener">Instagram</a></p>
    </div>
    <div><h2>Quick Links</h2><ul><li><a href="index.html">Home</a></li><li><a href="why-us.html">Why Us</a></li><li><a href="meet-the-team.html">Meet the Team</a></li><li><a href="contact.html">Contact Us</a></li><li><a href="{BOOK_URL}" target="_blank" rel="noopener">Book Online</a></li></ul></div>
    <div><h2>Treatments</h2><ul>{svc}</ul></div>
    <div><h2>Office Hours</h2><ul><li>Monday to Thursday</li><li>7:00 AM to 4:00 PM</li><li>Friday to Sunday</li><li>Closed</li></ul></div>
  </div>
  <div class="container footer-bottom"><p>© <span id="year">2026</span> George Family &amp; Cosmetic Dentistry. All Rights Reserved. <a href="privacy-policy.html">Privacy Policy</a> · <a href="terms-and-conditions.html">Terms &amp; Conditions</a></p></div>
</footer>
'''


SITE = 'https://www.georgefamilydental.com'
SITE_NAME = 'George Family & Cosmetic Dentistry'
SOCIAL = ['https://www.facebook.com/GeorgeFamilyandCosmeticDentistry', 'https://www.instagram.com/georgefamilydental/']


def page_url(slug):
    return SITE + '/' if slug == 'index' else f'{SITE}/{slug}'


def plain(s):
    """Text without tags or HTML entities, for JSON-LD and social tags."""
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def schema(m, slug):
    """JSON-LD for the page: the practice, the website, this page, its breadcrumb and what it is about."""
    url = page_url(slug)
    dentist_id = SITE + '/#dentist'
    graph = [{
        '@type': 'Dentist', '@id': dentist_id, 'name': SITE_NAME, 'url': SITE + '/',
        'logo': SITE + '/images/logo-footer.png', 'image': SITE + '/images/hero-team.webp',
        'telephone': '+1-' + PHONE, 'email': EMAIL,
        'address': {'@type': 'PostalAddress', 'streetAddress': '601 Brandywine Ct', 'addressLocality': 'Old Hickory',
                    'addressRegion': 'TN', 'postalCode': '37138', 'addressCountry': 'US'},
        'hasMap': 'https://www.google.com/maps/search/?api=1&query=601+Brandywine+Ct+Old+Hickory+TN+37138',
        'areaServed': [{'@type': 'City', 'name': 'Old Hickory, TN'}, {'@type': 'City', 'name': 'Nashville, TN'}],
        'openingHoursSpecification': [{'@type': 'OpeningHoursSpecification',
                                       'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday'],
                                       'opens': '07:00', 'closes': '16:00'}],
        'sameAs': SOCIAL,
    }, {
        '@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': SITE_NAME,
        'publisher': {'@id': dentist_id}, 'inLanguage': 'en-US',
    }]
    page = {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': plain(m['title']),
            'description': plain(m['description']), 'isPartOf': {'@id': SITE + '/#website'},
            'about': {'@id': dentist_id}, 'inLanguage': 'en-US'}
    if m.get('hero_img'):
        page['primaryImageOfPage'] = {'@type': 'ImageObject', 'url': f"{SITE}/images/{m['hero_img']}"}
    if slug == 'contact':
        page['@type'] = 'ContactPage'
    if slug in ('why-us', 'meet-the-team'):
        page['@type'] = 'AboutPage'
    if slug != 'index':
        items = [('Home', SITE + '/')]
        if m.get('parent'):
            label, href = m['parent'].split('|')
            items.append((plain(label), page_url(href.split('.html')[0]) + ('#services' if '#services' in href else '')))
        items.append((plain(m['crumb']), url))
        page['breadcrumb'] = {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]}
    graph.append(page)
    names = {s: n for s, n, _ in SERVICES}
    if slug in names:
        graph.append({'@type': 'Service', '@id': url + '#service', 'name': names[slug], 'serviceType': names[slug],
                      'url': url, 'description': plain(m['description']), 'provider': {'@id': dentist_id},
                      'areaServed': {'@type': 'City', 'name': 'Nashville, TN'}})
        page['mainEntity'] = {'@id': url + '#service'}
    if slug == 'index':
        graph.append({'@type': 'OfferCatalog', 'name': 'Dental treatments', 'itemListElement': [
            {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': n, 'url': page_url(s)}} for s, n, _ in SERVICES]})
    if slug == 'meet-the-team':
        graph += [
            {'@type': 'Person', 'name': 'Dr. Brian J. George', 'honorificSuffix': 'DMD', 'jobTitle': 'Dentist',
             'image': SITE + '/images/dr-george.webp', 'worksFor': {'@id': dentist_id},
             'alumniOf': {'@type': 'CollegeOrUniversity', 'name': 'University of Louisville'}},
            {'@type': 'Person', 'name': 'Dr. Ashley Roark', 'honorificSuffix': 'DMD', 'jobTitle': 'Board Certified Orthodontist',
             'image': SITE + '/images/dr-roark.webp', 'worksFor': {'@id': dentist_id},
             'alumniOf': [{'@type': 'CollegeOrUniversity', 'name': 'University of Louisville'},
                          {'@type': 'CollegeOrUniversity', 'name': 'University of Kentucky'}]},
        ]
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1).replace('</', '<\\/')


def head(m, slug):
    title, desc = m['title'], m['description']
    url = page_url(slug)
    img = m.get('hero_img') or 'hero-team.webp'
    robots = m.get('robots', 'index, follow, max-image-preview:large')
    return f'''<!DOCTYPE html>
<html lang="en-US">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <meta name="robots" content="{robots}">
{'' if slug == '404' else f'  <link rel="canonical" href="{url}">' + chr(10)}  <meta name="theme-color" content="#2e4f4d">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{html.escape(SITE_NAME)}">
  <meta property="og:locale" content="en_US">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/images/{img}">
  <meta property="og:image:alt" content="{m.get('hero_alt', html.escape(SITE_NAME))}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="images/logo-footer.png">
  <link rel="apple-touch-icon" href="images/logo-footer.png">
  <link rel="preload" as="image" href="images/{img}" fetchpriority="high">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&family=Tenor+Sans&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles.css">
  <script>document.documentElement.classList.add('js');</script>
  <script type="application/ld+json">
{schema(m, slug)}
  </script>
</head>
<body>
<div class="preloader" id="preloader"><div class="loading-container"><div class="loading"></div><img id="loading-icon" src="images/logo-footer.png" alt="" width="150" height="133"></div></div>

'''


SCRIPTS = '''
<div class="modal" id="videoModal" aria-hidden="true">
  <div class="modal-box" role="dialog" aria-label="In-office same-day crown video">
    <button class="modal-close" id="closeVideo" aria-label="Close video">×</button>
    <div class="modal-video" id="modalVideo"><p>Loading video…</p></div>
  </div>
</div>
<script src="js/lenis.min.js"></script>
<script src="js/gsap.min.js"></script>
<script src="js/ScrollTrigger.min.js"></script>
<script src="js/SplitText.min.js"></script>
<script src="script.js"></script>
</body>
</html>
'''


def page_hero(m):
    """Same hero as the homepage: full photo, title bottom-left, text bottom-right, scroll scene."""
    crumbs = ['<a href="index.html">Home</a>']
    if m.get('parent'):
        label, href = m['parent'].split('|')
        crumbs.append(f'<a href="{href}">{label}</a>')
    crumbs.append(f'<span>{m["crumb"]}</span>')
    trail = ' <span aria-hidden="true">/</span> '.join(crumbs)
    style = f"--hero-img:url('images/{m['hero_img']}');"
    if m.get('hero_pos'):
        style += f" --hero-pos:{m['hero_pos']};"
    if m.get('hero_mpos'):
        style += f" --hero-mpos:{m['hero_mpos']};"
    lead = f'<p class="fade-up">{m["lead"]}</p>' if m.get('lead') else ''
    return f'''<!-- ============ HERO ============ -->
<section class="hero hero-full inner-hero">
  <div class="hero-bg" style="{style}" role="img" aria-label="{m.get("hero_alt", "")}"></div>
  <div class="hero-shade" aria-hidden="true"></div>
  <div class="hero-cover" aria-hidden="true"></div>
  <div class="container hero-bottom">
    <div class="hero-title">
      <nav class="breadcrumb fade-up" aria-label="Breadcrumb">{trail}</nav>
      <h1 class="split-chars">{m["h1"]}</h1>
    </div>
    <div class="hero-side">{lead}</div>
  </div>
</section>
'''


def cta(img, title, text, label, href, external=False):
    tgt = ' target="_blank" rel="noopener"' if external else ''
    return f'''<section class="cta-banner" style="--cta-img:url('images/{img}')">
  <div class="container">
    <span class="eyebrow light fade-up">Get Started</span>
    <h2 class="split-chars">{title}</h2>
    <p class="fade-up" data-delay="100">{text}</p>
    <div class="banner-btns fade-up" data-delay="200">
      <a href="{href}" class="btn btn-white"{tgt}>{label} <span class="play-dot">↗</span></a>
      <a href="tel:{PHONE}" class="btn btn-outline-white">Call {PHONE} <span class="play-dot">☏</span></a>
    </div>
  </div>
</section>
'''


def svc_links(current):
    idx = [s for s, _, _ in SERVICES].index(current)
    picks = [SERVICES[(idx + k) % len(SERVICES)] for k in range(1, 5)]
    cards = ''.join(
        f'<a href="{s}.html" class="svc-link fade-up" data-delay="{i * 100}"><img src="images/{img}" alt="" loading="lazy"><span>{esc(n)}</span></a>'
        for i, (s, n, img) in enumerate(picks))
    return f'''<section class="section bg-light">
  <div class="container">
    <div class="section-head">
      <span class="eyebrow fade-up">More Treatments</span>
      <h2 class="split-chars">Explore <span class="accent">Other Services</span></h2>
    </div>
    <div class="svc-links">{cards}</div>
  </div>
</section>
'''


def expand(body):
    body = body.replace('{{BOOK}}', BOOK_URL).replace('{{PHONE}}', PHONE).replace('{{EMAIL}}', EMAIL)
    body = re.sub(r'\{\{ICON:([a-z]+)\}\}', lambda mo: icon(mo.group(1)), body)
    body = re.sub(r'\{\{SVC_LINKS:([a-z-]+)\}\}', lambda mo: svc_links(mo.group(1)), body)
    def _cta(mo):
        parts = [p.strip() for p in mo.group(1).split('|')]
        return cta(*parts[:5], external=parts[4].startswith('http'))
    return re.sub(r'\{\{CTA\s*(.*?)\}\}', _cta, body, flags=re.S)


def build(path):
    src = path.read_text(encoding='utf-8')
    meta_block, rest = re.match(r'\s*<!--(.*?)-->(.*)', src, re.S).groups()
    m = {}
    for line in meta_block.strip().splitlines():
        k, v = line.split(':', 1)
        m[k.strip()] = v.strip()
    if '@@hero' in rest:
        hero, body = rest.split('@@hero', 1)[1].split('@@body', 1)
    else:
        hero, body = page_hero(m), rest.split('@@body', 1)[-1]
    out = (head(m, path.stem) + header(m.get('active', '')) + expand(hero).strip() + '\n</div>\n\n<main>\n'
           + expand(body).strip() + '\n</main>\n\n' + footer() + SCRIPTS)
    out = finish_images(out)
    out_path = ROOT / (path.stem + '.html')
    out_path.write_text(out, encoding='utf-8')
    return path.stem, m, out

_dims = {}


def finish_images(page):
    """Give every image its real width and height (stops layout shift) and lazy-load all but the header logo."""
    def fix(mo):
        tag = mo.group(0)
        src = re.search(r'src="(images/[^"]+)"', tag)
        if src and 'width=' not in tag and Image:
            f = ROOT / src.group(1)
            if f not in _dims:
                with Image.open(f) as im:
                    _dims[f] = im.size
            w, h = _dims[f]
            tag = tag.replace('<img ', f'<img width="{w}" height="{h}" ', 1)
        if 'loading=' not in tag and 'logo' not in tag:
            tag = tag.replace('<img ', '<img loading="lazy" decoding="async" ', 1)
        return tag
    return re.sub(r'<img [^>]*>', fix, page)


def to_live(page):
    """Rewrite links for upload: why-us.html becomes /why-us, matching the live site's URLs."""
    page = re.sub(r'href="index\.html(#[^"]*)?"', lambda mo: f'href="/{mo.group(1) or ""}"', page)
    page = re.sub(r'href="([a-z0-9-]+)\.html(#[^"]*)?"', lambda mo: f'href="/{mo.group(1)}{mo.group(2) or ""}"', page)
    page = re.sub(r'(src|href)="(images/|js/|styles\.css|script\.js)', r'\1="/\2', page)
    return page.replace("url('images/", "url('/images/")


def write_extras(built, dist):
    today = datetime.date.today().isoformat()
    urls = [page_url(slug) for slug, m, _ in built if 'noindex' not in m.get('robots', '') and slug != '404']
    urls.sort(key=lambda u: (u != SITE + '/', u))
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               + ''.join(f'  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n')
    robots = f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n'
    for folder in (ROOT, dist):
        (folder / 'sitemap.xml').write_text(sitemap, encoding='utf-8')
        (folder / 'robots.txt').write_text(robots, encoding='utf-8')
    # Vercel serves /why-us from why-us.html with this; Netlify and Cloudflare Pages do it by default
    (dist / 'vercel.json').write_text('{\n  "cleanUrls": true,\n  "trailingSlash": false\n}\n', encoding='utf-8')


def make_dist(built):
    """dist/ is the folder to upload: live-site URLs, and only the files the pages use."""
    dist = ROOT / 'dist'
    if dist.exists():
        shutil.rmtree(dist)
    (dist / 'images').mkdir(parents=True)
    used = set()
    for slug, m, page in built:
        live = to_live(page)
        (dist / f'{slug}.html').write_text(live, encoding='utf-8')
        used.update(re.findall(r'/images/([\w.-]+)', live))
    css = (ROOT / 'styles.css').read_text(encoding='utf-8')
    used.update(re.findall(r"images/([\w.-]+)", css))
    for f in sorted(used):
        if (ROOT / 'images' / f).exists():
            shutil.copy2(ROOT / 'images' / f, dist / 'images' / f)
    shutil.copytree(ROOT / 'js', dist / 'js')
    for f in ('styles.css', 'script.js'):
        shutil.copy2(ROOT / f, dist / f)
    write_extras(built, dist)
    return len(used)


if __name__ == '__main__':
    built = [build(p) for p in sorted(PAGES.glob('*.html'))]
    print('built', len(built), 'pages; dist/ has', make_dist(built), 'images')
