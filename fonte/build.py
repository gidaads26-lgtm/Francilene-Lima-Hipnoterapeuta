#!/usr/bin/env python3
"""
Gera o site da Francilene Lima de Sousa.

Como usar:
  1. Edite os dados abaixo (contato, endereço, domínio, depoimentos, fotos).
  2. Rode:  python3 build.py
  3. O site pronto sai na pasta ../site (index.html, og-image.jpg, ícones).

Os textos das seções ficam no template.html. Este arquivo cuida só dos dados.
"""
import base64, html, json, os, re, subprocess, sys, urllib.parse
from datetime import date

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, '..', 'site')

# ------------------------------------------------------------------
# DADOS DA PROFISSIONAL
# ------------------------------------------------------------------
NOME = 'Francilene Lima de Sousa'
NOME_CURTO = 'Francilene'
PROFISSAO = 'Hipnoterapeuta Clínica'

# WhatsApp: DDI + DDD + número, só dígitos
WHATSAPP = '5511930799296'
TELEFONE_EXIBICAO = '+55 11 93079-9296'

INSTAGRAM = 'https://www.instagram.com/francilenehipnoterapeuta/'

ENDERECO = {
    'rua': 'Rua Arthur Sampaio Moreira, 173',
    'bairro': 'Centro',
    'cidade': 'Diadema',
    'uf': 'SP',
    'cep': '09911-010',
}

# Domínio final, com https e sem barra no fim. Ex.: 'https://www.francilenehipnose.com.br'
# Enquanto estiver vazio, o site usa endereços relativos para a imagem de compartilhamento.
DOMINIO = 'https://francilenelimahipnoterapeuta.vercel.app'

# Link do perfil no Google Meu Negócio. Vazio = abre uma busca no Google Maps.
GOOGLE_NEGOCIO = ''

# ------------------------------------------------------------------
# FOTOS (pasta fonte/fotos). Largura máxima recomendada: 1000px.
# ------------------------------------------------------------------
FOTO_HERO = 'fotos/hero.jpg'
FOTO_SOBRE = 'fotos/quem-sou-eu.jpg'
# Fotos do consultório (verticais). Com 2 ou mais, o site mostra as 2 primeiras
# em cápsulas sobrepostas; com 1, uma cápsula; sem nenhuma, o aviso "em breve".
FOTOS_CONSULTORIO = [
    ('fotos/consultorio-1.jpg', 'Recepção do consultório em Diadema, com balcão de mármore e parede vinho'),
    ('fotos/consultorio-2.jpg', 'Logotipo dourado na parede da recepção do consultório'),
]

# ------------------------------------------------------------------
# DEPOIMENTOS: só reais e autorizados. Lista vazia = a seção não aparece.
# 'foto' é opcional (caminho em fotos/). Sem foto, aparece a inicial do nome.
# ------------------------------------------------------------------
DEPOIMENTOS = [
    # {'nome': 'Maria S.', 'tema': 'Ansiedade', 'texto': 'Texto autorizado pela pessoa.', 'foto': ''},
]

TITULO = f'{NOME} | {PROFISSAO}'
# Texto que aparece embaixo do título na prévia do link (WhatsApp mostra cerca de 2 linhas)
DESCRICAO_CURTA = 'Hipnose clínica para ansiedade e depressão, em Diadema/SP e online. Agende sua consulta de avaliação.'
DESCRICAO = ('Hipnoterapeuta clínica em Diadema/SP e online. Hipnose clínica para ansiedade, '
             'depressão e outras dores emocionais. Agende sua consulta de avaliação pelo WhatsApp.')

# ------------------------------------------------------------------
ICO_WA = ('<path d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.08-.3-.15-1.26-.46-2.39-1.48-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.8.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.3 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35M12.05 21.79h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88 2.64 0 5.12 1.03 6.99 2.9a9.83 9.83 0 0 1 2.89 6.99c0 5.45-4.44 9.88-9.88 9.88m8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.89a11.82 11.82 0 0 0-3.48-8.41z"/>')
ICO_IG = '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.4" cy="6.6" r=".7" fill="currentColor" stroke="none"/>'


def b64(caminho, mime='image/jpeg'):
    with open(os.path.join(AQUI, caminho), 'rb') as f:
        return f'data:{mime};base64,' + base64.b64encode(f.read()).decode()


def esc(t):
    return html.escape(t, quote=True)


def montar_depoimentos():
    if not DEPOIMENTOS:
        return ''
    cards = []
    for i, d in enumerate(DEPOIMENTOS[:3]):
        foto = d.get('foto')
        if foto and os.path.exists(os.path.join(AQUI, foto)):
            avatar = f'<img src="{b64(foto)}" alt="" width="56" height="56">'
        else:
            avatar = f'<span aria-hidden="true">{esc(d["nome"].strip()[:1].upper())}</span>'
        cards.append(
            f'<figure class="dep rv" style="--i:{i}"><blockquote>{esc(d["texto"])}</blockquote>'
            f'<figcaption><span class="av">{avatar}</span><span><b>{esc(d["nome"])}</b>'
            f'<small>{esc(d.get("tema", ""))}</small></span></figcaption></figure>')
    n = len(cards)
    return f'''<style>
.deps{{background:var(--fundo)}}
.deps .grade{{display:grid;grid-template-columns:repeat({n},minmax(0,1fr));gap:22px;max-width:{n*380}px;margin:0 auto}}
.dep{{margin:0;background:var(--branco);border-radius:32px;padding:32px 28px;box-shadow:inset 0 0 0 1px var(--salvia);display:flex;flex-direction:column;gap:22px}}
.dep blockquote{{margin:0;font:400 1.18rem/1.55 var(--serif)}}
.dep blockquote::before{{content:"\\201C";display:block;font-size:2.6rem;line-height:.8;color:var(--vinho)}}
.dep figcaption{{display:flex;align-items:center;gap:14px;margin-top:auto}}
.av{{width:44px;height:62px;border-radius:999px;overflow:hidden;background:var(--salvia);display:grid;place-items:center;font:400 1.3rem var(--serif);color:var(--oliva-2);flex:none}}
.av img{{width:100%;height:100%;object-fit:cover}}
.dep b{{display:block}}.dep small{{color:var(--suave)}}
@media (max-width:860px){{.deps .grade{{grid-template-columns:minmax(0,1fr)}}}}
</style>
<section class="sec deps" id="depoimentos">
  <div class="wrap">
    <div class="cabeca"><h2 class="tt">O que dizem sobre o atendimento</h2></div>
    <div class="grade">{"".join(cards)}</div>
  </div>
</section>'''


def montar_consultorio():
    aneis = '<span class="anel dois" aria-hidden="true"></span><span class="anel" aria-hidden="true"></span>'
    fotos = [(f, alt) for f, alt in FOTOS_CONSULTORIO if os.path.exists(os.path.join(AQUI, f))]
    if not fotos:
        vazio = ('<div class="vazio"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" '
                 'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21c0-5 0-8-4-11"/>'
                 '<path d="M12 21c0-4 1-7 5-9"/><path d="M8 10C5.5 9 4.5 6.5 5 4c3 .4 4 3 3 6zM17 12c2.5-1 3.5-3.5 3-6-3 .4-4 3-3 6z"/>'
                 '<path d="M7 21h10"/></svg>Fotos do consultório em breve</div>')
        return f'<div class="cap-wrap cap-abre">{aneis}<div class="cap">{vazio}</div></div>'
    img = lambda f, alt: f'<img src="{b64(f)}" alt="{esc(alt)}" width="800" height="1177">'
    if len(fotos) == 1:
        return f'<div class="cap-wrap cap-abre">{aneis}<div class="cap">{img(*fotos[0])}</div></div>'
    return ('<div class="galeria">'
            f'<div class="cap-wrap cap-abre g1">{aneis}<div class="cap">{img(*fotos[0])}</div></div>'
            f'<div class="cap-wrap cap-abre g2"><div class="cap">{img(*fotos[1])}</div></div>'
            '</div>')


def main():
    e = ENDERECO
    endereco_linha = f'{e["rua"]}, {e["bairro"]}, {e["cidade"]}/{e["uf"]}, <span style="white-space:nowrap">CEP {e["cep"]}.</span>'
    endereco_html = f'{e["rua"]}<br>{e["bairro"]}, {e["cidade"]}/{e["uf"]}<br>CEP {e["cep"]}'
    q = f'{e["rua"]}, {e["bairro"]}, {e["cidade"]} - {e["uf"]}, {e["cep"]}'
    mapa = 'https://www.google.com/maps/search/?api=1&query=' + urllib.parse.quote(q)
    google = GOOGLE_NEGOCIO or ('https://www.google.com/maps/search/?api=1&query='
                                + urllib.parse.quote(f'{NOME} Hipnoterapeuta, {e["rua"]}, {e["cidade"]}'))
    wa = lambda m: f'https://wa.me/{WHATSAPP}?text=' + urllib.parse.quote(m)
    wa_agendar = wa(f'Olá, {NOME_CURTO}! Vim pelo site e gostaria de agendar uma consulta de avaliação.')
    wa_duvida = wa(f'Olá, {NOME_CURTO}! Vim pelo site e tenho uma dúvida antes de agendar.')

    base = DOMINIO.rstrip('/')
    url_site = (base + '/') if base else ''
    og_img = (base + '/og-image.jpg?v=3') if base else 'og-image.jpg?v=3'

    jsonld = {
        '@context': 'https://schema.org', '@type': 'ProfessionalService',
        'name': f'{NOME}, {PROFISSAO}', 'description': DESCRICAO,
        'image': og_img.split('?')[0], 'telephone': '+' + WHATSAPP,
        'address': {'@type': 'PostalAddress', 'streetAddress': e['rua'], 'addressLocality': e['cidade'],
                    'addressRegion': e['uf'], 'postalCode': e['cep'], 'addressCountry': 'BR'},
        'areaServed': 'Diadema', 'sameAs': [INSTAGRAM],
    }
    if url_site:
        jsonld['url'] = url_site

    head = [f'<title>{esc(TITULO)}</title>',
            f'<meta name="description" content="{esc(DESCRICAO)}">',
            '<meta name="theme-color" content="#46523A">']
    if url_site:
        head.append(f'<link rel="canonical" href="{url_site}">')
    head += [
        '<meta property="og:type" content="website">', '<meta property="og:locale" content="pt_BR">',
        f'<meta property="og:site_name" content="{esc(NOME)}">',
        f'<meta property="og:title" content="{esc(TITULO)}">',
        f'<meta property="og:description" content="{esc(DESCRICAO_CURTA)}">',
    ]
    if url_site:
        head.append(f'<meta property="og:url" content="{url_site}">')
    head += [
        f'<meta property="og:image" content="{og_img}">',
        *([f'<meta property="og:image:secure_url" content="{og_img}">'] if og_img.startswith('https://') else []),
        '<meta property="og:image:type" content="image/jpeg">', '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{esc(NOME)}, {esc(PROFISSAO)} em Diadema/SP e online">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{esc(TITULO)}">',
        f'<meta name="twitter:description" content="{esc(DESCRICAO_CURTA)}">',
        f'<meta name="twitter:image" content="{og_img}">',
        '<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">',
        '<link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">',
        '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False) + '</script>',
    ]

    s = open(os.path.join(AQUI, 'template.html'), encoding='utf-8').read()
    trocas = {
        'HEAD': '\n'.join(head), 'WA_AGENDAR': esc(wa_agendar), 'WA_DUVIDA': esc(wa_duvida),
        'WHATS': WHATSAPP, 'NOME_CURTO': NOME_CURTO, 'INSTAGRAM': INSTAGRAM, 'GOOGLE': esc(google),
        'MAPA': esc(mapa), 'IMG_HERO': b64(FOTO_HERO), 'IMG_SOBRE': b64(FOTO_SOBRE),
        'CONSULTORIO': montar_consultorio(), 'DEPOIMENTOS': montar_depoimentos(),
        'ENDERECO_HTML': endereco_html, 'ENDERECO_LINHA': endereco_linha,
        'ANO': str(date.today().year), 'ICO_WA': ICO_WA, 'ICO_IG': ICO_IG,
    }
    for k, v in trocas.items():
        s = s.replace('{{' + k + '}}', v)
    sobra = re.findall(r'\{\{[A-Z_]+\}\}', s)
    if sobra:
        sys.exit('Faltou preencher: ' + ', '.join(sorted(set(sobra))))

    os.makedirs(SAIDA, exist_ok=True)
    with open(os.path.join(SAIDA, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(s)
    subprocess.run([sys.executable, os.path.join(AQUI, 'gerar_imagens.py')], check=True)
    print('Site gerado em', os.path.normpath(SAIDA), f'({len(s)//1024} KB)')


if __name__ == '__main__':
    main()
