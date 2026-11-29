"""Gera o site bilingue (PT + EN) do Visto Pela Última Vez.
Uso: build_site2.py textos-squarespace.json letterboxd-criticas.json PASTA_DO_SITE
As imagens já têm de estar em PASTA_DO_SITE/assets/img (capas/<slug>.webp, logo.webp, inicio.webp)."""
import json, os, re, sys, unicodedata, html as H

textos_path, lb_path, out = sys.argv[1:4]
extra_dir = sys.argv[4] if len(sys.argv) > 4 else None
d = json.load(open(textos_path, encoding='utf-8'))
lb = json.load(open(lb_path, encoding='utf-8'))

MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
LB_URL = 'https://boxd.it/oiez'
IG = 'https://www.instagram.com/visto_pelaultimavez'
TXT = {
    'pt': dict(tag=('No cinema, na televisão, na internet ou em sonhos.', 'Memórias cinematográficas e não só.'),
               about='Sobre', contact='Contacto', posts='Publicações', featured='Em destaque',
               all='Todas as publicações →', more='Leia mais →', prev='Anterior', next='Próximo', home='início'),
    'en': dict(tag=('In the cinema, on television, on the internet or in dreams.', 'Film memories and more.'),
               about='About', contact='Contact', posts='Posts', featured='Featured',
               all='All posts →', more='Read more →', prev='Previous', next='Next', home='home'),
}
PATHS = {'pt': dict(about='sobre/', contact='contacto/', posts='publicacoes/'),
         'en': dict(about='en/about/', contact='en/contact/', posts='en/posts/')}

# Título no Letterboxd -> título do texto no site
MAP = {"Crossing": "A Travessia (2024)", "The Beast": "A Besta (2023)", "The Sweet East": "A Doce Costa Leste (2023)",
       "La Chimera": "A Quimera (2023)", "American Fiction": "Ficção Americana (2023) / Desconhecidos (2023)",
       "Challengers": "Challengers (2024)", "The Palace": "O Hotel Palace (2023)", "Civil War": "Guerra Civil (2024)",
       "Evil Does Not Exist": "O Mal Não Está Aqui (2023)", "And the King Said, What a Fantastic Machine": "Máquina Fantástica (2023)",
       "Monster": "Culpado - Inocente - Monstro (2023)", "Love Lies Bleeding": "Amor em Sangue (2024)", "Yannick": "Yannick (2023)",
       "The Iron Claw": "Iron Claw (2023)", "Testament": "Parece que Estou a + (2023)", "Perfect Days": "Dias Perfeitos (2023)",
       "The Holdovers": "Os Excluídos (2023)", "Home": "Baan (2023)"}
EN_TITLE = {"American Fiction": "American Fiction (2023) / All of Us Strangers (2023)"}


def slugify(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-zA-Z0-9]+', '-', t.lower()).strip('-')


def clean(h):
    h = h.replace(' ', ' ')
    h = re.sub(r'^\s*</p>', '', h)
    if '</div>' in h:
        h = h[:h.index('</div>')]
    h = re.sub(r'<p>\s*\[Venue:[^\]]*\]\s*</p>', '', h)
    h = re.sub(r'<p>(\s|<br>)*</p>\n?', '', h)
    h = re.sub(r'<p>(\s|<br>)+', '<p>', h)
    h = re.sub(r'(<br>\s*)+</p>', '</p>', h)
    h = h.replace('<b>', '<strong>').replace('</b>', '</strong>').replace('<i>', '<em>').replace('</i>', '</em>')
    h = re.sub(r'[ \t]{2,}', ' ', h)
    h = re.sub(r' +</p>', '</p>', h)
    h = re.sub(r'</p>\s*<p>', '</p>\n<p>', h)
    return h.strip()


def fdate(iso, lang):
    y, m, dd = iso.split('-')
    return f"{int(dd)} de {MESES[int(m)-1]} de {y}" if lang == 'pt' else f"{int(dd)} {MONTHS[int(m)-1]} {y}"


posts, by_title = [], {}
for p in d:
    slug = slugify(p['title'])
    cover = f'assets/img/capas/{slug}.webp'
    if not os.path.exists(os.path.join(out, cover)):
        cover = None
    ex = re.sub(r'</?p>', '', clean(p['excerpt'])).strip()
    post = dict(title=p['title'], slug=slug, date=p['date'], body=clean(p['html']), excerpt=ex, cover=cover, en=None, caps=p.get('img_captions', []))
    posts.append(post)
    by_title[p['title']] = post

for r in lb:
    if r['title'] in MAP and r.get('en_html'):
        post = by_title[MAP[r['title']]]
        en_title = EN_TITLE.get(r['title'], f"{r['title']} ({r['year']})")
        body = clean(r['en_html'])
        paras = [re.sub(r'<[^>]+>', '', m) for m in re.findall(r'<p>(.*?)</p>', body, re.S)]
        first = next((x for x in paras if len(x) > 120), paras[0] if paras else '')
        exc = H.escape(first[:260].rsplit(' ', 1)[0] + '…' if len(first) > 260 else first)
        post['en'] = dict(title=en_title, slug=slugify(en_title), body=body, excerpt=exc)

if extra_dir:
    meta = json.load(open(os.path.join(extra_dir, 'meta.json'), encoding='utf-8'))
    for post in posts:
        f = os.path.join(extra_dir, post['slug'] + '.html')
        if post['en'] is None and os.path.exists(f):
            t = meta['titles'][post['slug']]
            post['en'] = dict(title=t, slug=slugify(t), body=open(f, encoding='utf-8').read().strip(), excerpt='')
        if post['en'] and post['title'] in meta['excerpts']:
            post['en']['excerpt'] = meta['excerpts'][post['title']]
        if post['en'] and post['slug'] == 'baan-2023':
            post['en']['body'] = re.sub(r'<p>Apesar de não deixar.*?</p>', meta['baan_paragraph'], post['en']['body'], flags=re.S)
CAP_EN = {'Ficção Americana, de Cord Jefferson': 'American Fiction, by Cord Jefferson', 'Desconhecidos, de Andrew Haigh': 'All of Us Strangers, by Andrew Haigh'}
MARK = re.compile(r'<p>\[\[IMG (\d+)\]\]</p>\n?')


def figure(post, k, lang):
    cap = post['caps'][k] if k < len(post['caps']) else ''
    if lang == 'en':
        cap = CAP_EN.get(cap, cap)
    fc = f'<figcaption>{H.escape(cap)}</figcaption>' if cap else ''
    return f'<figure><img src="{{ROOT}}assets/img/textos/{post["slug"]}-{k}.webp" alt="" loading="lazy">{fc}</figure>\n'


def with_images(post, lang):
    if lang == 'pt':
        return MARK.sub(lambda m: figure(post, int(m.group(1)), 'pt'), post['body'])
    # inglês: as imagens entram na mesma posição relativa (por parágrafos) que têm no texto português
    pt_blocks = re.findall(r'<p>.*?</p>', post['body'], re.S)
    marks = [(i, int(MARK.match(b + '\n').group(1))) for i, b in enumerate(pt_blocks) if MARK.match(b + '\n')]
    if not marks:
        return post['en']['body']
    total = max(len(pt_blocks) - len(marks), 1)
    en_blocks = re.split(r'(?<=</p>)\n?', post['en']['body'])
    en_blocks = [b for b in en_blocks if b.strip()]
    inserts = {}
    for i, k in marks:
        text_before = sum(1 for b in pt_blocks[:i] if not MARK.match(b + '\n'))
        pos = round(text_before / total * len(en_blocks))
        inserts.setdefault(pos, []).append(k)
    out = []
    for j in range(len(en_blocks) + 1):
        for k in inserts.get(j, []):
            out.append(figure(post, k, 'en').strip())
        if j < len(en_blocks):
            out.append(en_blocks[j])
    return '\n'.join(out)


posts.sort(key=lambda x: x['date'], reverse=True)
en_posts = [p for p in posts if p['en']]

ICON_LB = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="5" cy="12" r="4"/><circle cx="12" cy="12" r="4"/><circle cx="19" cy="12" r="4"/></svg>'
ICON_IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.3" cy="6.7" r="1.1" class="dot"/></svg>'


def page(lang, path, title, body, active='', desc='', alt=None):
    r = '../' * path.count('/')
    T, P = TXT[lang], PATHS[lang]
    nav = ''.join('<a href="%s%s"%s>%s</a>' % (r, P[k], ' class="active"' if active == k else '', T[k])
                  for k in ('about', 'contact', 'posts'))
    home = r + ('en/' if lang == 'en' else '')
    other = 'en' if lang == 'pt' else 'pt'
    if alt is None:
        alt = 'en/' if lang == 'pt' else ''
    if lang == 'pt':
        sw = f'<span class="lang"><strong>PT</strong> · <a href="{r}{alt}" hreflang="en" lang="en">EN</a></span>'
    else:
        sw = f'<span class="lang"><a href="{r}{alt}" hreflang="pt" lang="pt">PT</a> · <strong>EN</strong></span>'
    site = 'Visto Pela Última Vez' if lang == 'pt' else 'Last Seen'
    full = site if not title else f'{title} — {site}'
    return f'''<!doctype html>
<html lang="{'pt-PT' if lang == 'pt' else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{H.escape(full)}</title>
<meta name="description" content="{H.escape(desc or ' '.join(T['tag']))}">
<link rel="canonical" href="https://visto-pela-ultima-vez.netlify.app/{path}">
<link rel="alternate" hreflang="{other}" href="https://visto-pela-ultima-vez.netlify.app/{alt}">
<link rel="icon" href="{r}assets/img/logo.webp">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500&family=EB+Garamond:ital,wght@0,400;0,600;1,400;1,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/style.css">
</head>
<body>
<header class="site-header">
  <nav class="nav-left">{nav}</nav>
  <a class="logo" href="{home}" aria-label="{site} — {T['home']}"><img src="{r}assets/img/logo.webp" alt="{site}"></a>
  <div class="nav-right">
    <a href="{LB_URL}" aria-label="Letterboxd" target="_blank" rel="noopener">{ICON_LB}</a>
    <a href="{IG}" aria-label="Instagram" target="_blank" rel="noopener">{ICON_IG}</a>
    {sw}
  </div>
</header>
<main>
{body}
</main>
<footer class="site-footer">
  <a href="{LB_URL}" target="_blank" rel="noopener">Letterboxd</a>
  <a class="logo" href="{home}"><img src="{r}assets/img/logo.webp" alt=""></a>
  <a href="{IG}" target="_blank" rel="noopener">Instagram</a>
</footer>
<script src="{r}assets/site.js"></script>
</body>
</html>
'''


DIVIDER = '<div class="divider" aria-hidden="true"><svg viewBox="0 0 1000 40" preserveAspectRatio="none"><polyline points="0,8 230,30 1000,10" /></svg></div>'


def post_url(p, lang):
    return f"publicacoes/{p['slug']}/" if lang == 'pt' else f"en/posts/{p['en']['slug']}/"


def ptitle(p, lang):
    return p['title'] if lang == 'pt' else p['en']['title']


def card(p, r, lang):
    ex = p['excerpt'] if lang == 'pt' else p['en']['excerpt']
    u = r + post_url(p, lang)
    img = (f'<a class="card-img" href="{u}"><img src="{r}{p["cover"]}" alt="" loading="lazy"></a>' if p['cover']
           else '<div class="card-img card-img--empty"></div>')
    exh = f'<p class="card-excerpt">{ex}</p>' if ex else ''
    return f'''<article class="card">
  {img}
  <div class="card-text">
    <time datetime="{p["date"]}">{fdate(p["date"], lang)}</time>
    <h2><a href="{u}">{H.escape(ptitle(p, lang))}</a></h2>
    {exh}
    <a class="more" href="{u}">{TXT[lang]["more"]}</a>
  </div>
</article>'''


def write(path, content):
    full = os.path.join(out, path, 'index.html')
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(content)


for lang, plist, root in (('pt', posts, ''), ('en', en_posts, 'en/')):
    T, P = TXT[lang], PATHS[lang]
    r = '../' * root.count('/')
    hero = f'''<section class="hero">
  <div class="hero-text"><h1>{'Visto Pela Última Vez' if lang == 'pt' else 'Last Seen'}</h1><p>{T['tag'][0]}</p><p>{T['tag'][1]}</p></div>
  <div class="hero-img"><img src="{r}assets/img/inicio.webp" alt=""></div>
</section>
{DIVIDER}
<section class="list">
  <h2 class="section-title">{T['featured']}</h2>
  {''.join(card(p, r, lang) for p in plist[:6])}
  <p class="all"><a href="{r}{P['posts']}">{T['all']}</a></p>
</section>'''
    write(root, page(lang, root, '', hero, alt='en/' if lang == 'pt' else ''))
    lp = P['posts']
    rr = '../' * lp.count('/')
    lst = f'<section class="list list--page"><h1 class="page-title">{T["posts"]}</h1>{"".join(card(p, rr, lang) for p in plist)}</section>'
    write(lp, page(lang, lp, T['posts'], lst, 'posts', alt=PATHS['en' if lang == 'pt' else 'pt']['posts']))
    for i, p in enumerate(plist):
        u = post_url(p, lang)
        rr = '../' * u.count('/')
        prv = plist[i-1] if i > 0 else None
        nxt = plist[i+1] if i + 1 < len(plist) else None
        pag = '<nav class="pager">'
        pag += (f'<a class="prev" href="{rr}{post_url(prv, lang)}"><span>{T["prev"]}</span>{H.escape(ptitle(prv, lang))}</a>'
                if prv else '<span></span>')
        pag += (f'<a class="next" href="{rr}{post_url(nxt, lang)}"><span>{T["next"]}</span>{H.escape(ptitle(nxt, lang))}</a>'
                if nxt else '<span></span>')
        pag += '</nav>'
        if lang == 'pt':
            alt = post_url(p, 'en') if p['en'] else 'en/posts/'
        else:
            alt = post_url(p, 'pt')
        body = f'''<article class="post">
  <header><time datetime="{p["date"]}">{fdate(p["date"], lang)}</time><h1>{H.escape(ptitle(p, lang))}</h1></header>
  <div class="post-body">
{with_images(p, lang).replace('{ROOT}', rr)}
  </div>
  {pag}
</article>'''
        desc = re.sub(r'<[^>]+>', '', p['excerpt'] if lang == 'pt' else p['en']['excerpt'])[:200]
        write(u, page(lang, u, ptitle(p, lang), body, 'posts', desc, alt))

sobre = '''<section class="simple"><h1 class="page-title">Quem sou</h1>
<p class="lead">Sempre gostei de cinema, na óptica do utilizador. Há pouco tempo comecei a escrever umas coisas sobre os filmes que tenho visto. São coisas interessantes? Quem sabe. Mas dá-me gozo escrevê-las.</p>
<p>Publiquei os meus primeiros textos numa página do Instagram, mas fui-me apercebendo de que a dimensão dos mesmos não se encaixava no formato publicação + caixa de comentários dessa plataforma. Por isso criei este blog. O qual está ligado a essa conta do Instagram e à minha conta no Letterboxd também.</p>
<p>Não pretendo ser regular ou consistente nas minhas publicações. Tal como não pretendo ter sempre alguma coisa de pertinente para dizer (às vezes, vá lá).</p></section>'''
about = '''<section class="simple"><h1 class="page-title">Who I am</h1>
<p class="lead">I've always loved cinema, from the user's point of view. Not long ago I started writing a few things about the films I've been watching. Are they interesting? Who knows. But I enjoy writing them.</p>
<p>I published my first texts on an Instagram page, but I gradually realised they were too long for that platform's post-plus-comments format. So I created this blog, which is linked to that Instagram account and to my Letterboxd account as well.</p>
<p>I don't intend to be regular or consistent with my posts. Nor do I intend to always have something relevant to say (sometimes, fine).</p></section>'''
write('sobre/', page('pt', 'sobre/', 'Sobre', sobre, 'about', alt='en/about/'))
write('en/about/', page('en', 'en/about/', 'About', about, 'about', alt='sobre/'))


def contact(lang):
    pt = lang == 'pt'
    title = 'Fala comigo.' if pt else 'Talk to me.'
    intro = ('Sugestões de filmes, elogios, correções, críticas, insultos, ou comentários maldosos. Prometo ler tudo, mas não prometo responder a nada.' if pt
             else "Film suggestions, compliments, corrections, criticism, insults or nasty comments. I promise to read everything, but I don't promise to reply to anything.")
    L = dict(first='Nome' if pt else 'First name', last='Sobrenome' if pt else 'Last name', email='E-mail' if pt else 'Email',
             msg='Mensagem' if pt else 'Message', req='(obrigatório)' if pt else '(required)', send='Enviar' if pt else 'Send')
    thanks = '/contacto/obrigado/' if pt else '/en/contact/thanks/'
    alt_txt = (f'Por enquanto, a melhor forma de me contactar é pelo <a href="{LB_URL}" target="_blank" rel="noopener">Letterboxd</a> ou pelo <a href="{IG}" target="_blank" rel="noopener">Instagram</a>.' if pt
               else f'For now, the best way to reach me is on <a href="{LB_URL}" target="_blank" rel="noopener">Letterboxd</a> or <a href="{IG}" target="_blank" rel="noopener">Instagram</a>.')
    return f'''<section class="contact">
  <div class="contact-intro"><h1 class="page-title">{title}</h1><p>{intro}</p>
    <p class="contact-icons"><a href="{LB_URL}" aria-label="Letterboxd" target="_blank" rel="noopener">{ICON_LB}</a> <a href="{IG}" aria-label="Instagram" target="_blank" rel="noopener">{ICON_IG}</a></p></div>
  <form class="contact-form" name="contacto" method="POST" data-netlify="true" netlify-honeypot="bot-field" action="{thanks}">
    <input type="hidden" name="form-name" value="contacto"><input type="hidden" name="lingua" value="{lang}">
    <p class="hidden"><label>Não preencher: <input name="bot-field"></label></p>
    <div class="row"><label>{L['first']} <small>{L['req']}</small><input name="nome" required></label>
    <label>{L['last']} <small>{L['req']}</small><input name="sobrenome" required></label></div>
    <label>{L['email']} <small>{L['req']}</small><input type="email" name="email" required></label>
    <label>{L['msg']} <small>{L['req']}</small><textarea name="mensagem" rows="5" required></textarea></label>
    <button type="submit">{L['send']}</button>
  </form>
  <div class="contact-alt" hidden><p>{alt_txt}</p></div>
</section>'''


write('contacto/', page('pt', 'contacto/', 'Contacto', contact('pt'), 'contact', alt='en/contact/'))
write('en/contact/', page('en', 'en/contact/', 'Contact', contact('en'), 'contact', alt='contacto/'))
write('contacto/obrigado/', page('pt', 'contacto/obrigado/', 'Obrigado',
      '<section class="simple"><h1 class="page-title">Obrigado.</h1><p>A mensagem chegou. Prometo ler.</p><p><a href="../../">← Voltar ao início</a></p></section>',
      'contact', alt='en/contact/thanks/'))
write('en/contact/thanks/', page('en', 'en/contact/thanks/', 'Thank you',
      '<section class="simple"><h1 class="page-title">Thank you.</h1><p>Your message arrived. I promise to read it.</p><p><a href="../../">← Back to home</a></p></section>',
      'contact', alt='contacto/obrigado/'))
print(len(posts), 'PT;', len(en_posts), 'EN')
