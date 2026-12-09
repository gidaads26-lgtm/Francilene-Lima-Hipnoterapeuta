#!/usr/bin/env python3
"""
Gera og-image.jpg (1200x630), apple-touch-icon.png (180px) e favicon-32.png na pasta ../site.
Chamado pelo build.py. Usa Marcellus e Urbanist se estiverem em fonte/fontes/;
sem elas, usa fontes parecidas do sistema.
"""
import os
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, '..', 'site')

OLIVA = (70, 82, 58); NOITE = (41, 50, 31); CLARO = (241, 243, 236)
CLARO_SUAVE = (205, 213, 191); OURO = (226, 201, 140)


def fonte(nomes, tam, peso=None):
    for n in nomes:
        for p in (os.path.join(AQUI, 'fontes', n), n):
            if os.path.exists(p):
                f = ImageFont.truetype(p, tam)
                if peso:
                    try:
                        f.set_variation_by_axes([peso])
                    except Exception:
                        pass
                return f
    return ImageFont.load_default(tam)


SERIF = ['Marcellus-Regular.ttf', '/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Regular.ttf']
SANS = ['Urbanist[wght].ttf', '/usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf']


def capsula(w, h, esc=4):
    m = Image.new('L', (w * esc, h * esc), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * esc - 1, h * esc - 1), radius=w * esc // 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def anel(base, caixa, cor, largura, esc=4):
    x0, y0, x1, y1 = caixa
    W, H = base.size
    camada = Image.new('RGBA', (W * esc, H * esc), (0, 0, 0, 0))
    ImageDraw.Draw(camada).rounded_rectangle((x0 * esc, y0 * esc, x1 * esc, y1 * esc),
                                             radius=(x1 - x0) * esc // 2, outline=cor, width=largura * esc)
    base.alpha_composite(camada.resize((W, H), Image.LANCZOS))


def quebra(d, texto, f, larg):
    linhas, atual = [], ''
    for p in texto.split():
        t = (atual + ' ' + p).strip()
        if d.textlength(t, font=f) <= larg:
            atual = t
        else:
            linhas.append(atual); atual = p
    linhas.append(atual)
    return linhas


def caber(d, linhas, nomes, tam, larg, peso=None):
    """Diminui a fonte até todas as linhas caberem na largura."""
    while tam > 12:
        f = fonte(nomes, tam, peso)
        if max(d.textlength(l, font=f) for l in linhas) <= larg:
            return f
        tam -= 1
    return fonte(nomes, tam, peso)


def og():
    """Imagem de compartilhamento 1200x630.
    O WhatsApp às vezes mostra só um quadrado do centro (630x630, de x=285 a 915):
    por isso a foto fica no meio e os textos ficam fora desse quadrado."""
    from PIL import ImageFilter
    W, H = 1200, 630
    img = Image.new('RGBA', (W, H), OLIVA + (255,))
    # luz dourada suave atrás da foto e sombra leve nas bordas
    luz = Image.new('L', (W, H), 0)
    ImageDraw.Draw(luz).ellipse((360, 40, 840, 600), fill=70)
    luz = luz.filter(ImageFilter.GaussianBlur(110))
    img.alpha_composite(Image.composite(Image.new('RGBA', (W, H), OURO + (255,)), Image.new('RGBA', (W, H), (0, 0, 0, 0)), luz))
    borda = Image.new('L', (W, H), 0)
    ImageDraw.Draw(borda).rectangle((0, 0, W, H), fill=90)
    ImageDraw.Draw(borda).ellipse((-150, -200, W + 150, H + 200), fill=0)
    borda = borda.filter(ImageFilter.GaussianBlur(90))
    img.alpha_composite(Image.composite(Image.new('RGBA', (W, H), NOITE + (255,)), Image.new('RGBA', (W, H), (0, 0, 0, 0)), borda))

    # foto em cápsula com anéis concêntricos (assinatura do site)
    cw, ch = 318, 466
    cx, cy = (W - cw) // 2, (H - ch) // 2
    anel(img, (cx - 58, cy - 58 + 20, cx + cw + 58, cy + ch + 58 - 20), OURO + (34,), 1)
    anel(img, (cx - 34, cy - 34, cx + cw + 34, cy + ch + 34), OURO + (80,), 1)
    anel(img, (cx - 14, cy - 14, cx + cw + 14, cy + ch + 14), OURO + (190,), 2)
    foto = Image.open(os.path.join(AQUI, 'fotos', 'hero.jpg')).convert('RGB')
    r = max(cw / foto.width, ch / foto.height)
    foto = foto.resize((round(foto.width * r), round(foto.height * r)), Image.LANCZOS)
    fx = (foto.width - cw) // 2
    foto = foto.crop((fx, 0, fx + cw, ch))
    img.paste(foto, (cx, cy), capsula(cw, ch))

    d = ImageDraw.Draw(img)
    larg = 222
    # coluna da esquerda: nome e profissão
    nome = ['Francilene', 'Lima de Sousa']
    fn = caber(d, nome, SERIF, 48, larg)
    fp = caber(d, ['Hipnoterapeuta clínica'], SANS, 22, larg, 500)
    alt_n = fn.size * 1.12
    bloco = alt_n * 2 + 26 + 2 + 22 + fp.size
    y = (H - bloco) / 2
    x = 50
    for l in nome:
        d.text((x, y), l, font=fn, fill=CLARO); y += alt_n
    y += 22
    d.line((x, y, x + 56, y), fill=OURO, width=2)
    y += 22
    d.text((x, y), 'Hipnoterapeuta clínica', font=fp, fill=CLARO_SUAVE)

    # coluna da direita: frase, cidade e selo
    xr = 1200 - 50 - larg
    frase = ['Hipnose clínica', 'para ansiedade', 'e depressão']
    ff = caber(d, frase, SERIF, 34, larg)
    fc = caber(d, ['Diadema/SP e online'], SANS, 21, larg, 500)
    fs = fonte(SANS, 19, 650)
    selo = 'Agende pelo WhatsApp'
    while d.textlength(selo, font=fs) + 40 > larg and fs.size > 12:
        fs = fonte(SANS, fs.size - 1, 650)
    alt_f = ff.size * 1.2
    bloco = alt_f * 3 + 14 + fc.size + 30 + 46
    y = (H - bloco) / 2
    for l in frase:
        d.text((xr, y), l, font=ff, fill=CLARO); y += alt_f
    y += 14
    d.text((xr, y), 'Diadema/SP e online', font=fc, fill=CLARO_SUAVE)
    y += fc.size + 30
    tw = d.textlength(selo, font=fs)
    d.rounded_rectangle((xr, y, xr + tw + 40, y + 46), radius=23, fill=OURO)
    d.text((xr + 20, y + 23), selo, font=fs, fill=NOITE, anchor='lm')
    img.convert('RGB').save(os.path.join(SAIDA, 'og-image.jpg'), quality=88, optimize=True, progressive=True)


def icone(tam, nome):
    esc = 4; T = tam * esc
    img = Image.new('RGBA', (T, T), OLIVA + (255,))
    d = ImageDraw.Draw(img)
    w = int(T * .46); h = int(T * .70)
    x0 = (T - w) // 2; y0 = (T - h) // 2
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=w // 2, outline=OURO, width=max(esc, int(T * .035)))
    f = fonte(SERIF, int(T * .42))
    d.text((T / 2, T / 2 + T * .01), 'F', font=f, fill=CLARO, anchor='mm')
    img.resize((tam, tam), Image.LANCZOS).save(os.path.join(SAIDA, nome))


if __name__ == '__main__':
    os.makedirs(SAIDA, exist_ok=True)
    og()
    icone(180, 'apple-touch-icon.png')
    icone(32, 'favicon-32.png')
