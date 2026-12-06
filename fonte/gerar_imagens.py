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


def fonte(nomes, tam):
    for n in nomes:
        for p in (os.path.join(AQUI, 'fontes', n), n):
            if os.path.exists(p):
                f = ImageFont.truetype(p, tam)
                return f
    return ImageFont.load_default(tam)


SERIF = ['Marcellus-Regular.ttf', '/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Regular.ttf']
SANS = ['Urbanist-Medium.ttf', 'Urbanist-Regular.ttf', '/usr/share/fonts/truetype/google-fonts/Poppins-Regular.ttf']
SANS_B = ['Urbanist-SemiBold.ttf', 'Urbanist-Bold.ttf', '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf']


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


def og():
    W, H = 1200, 630
    img = Image.new('RGBA', (W, H), OLIVA + (255,))
    # luz suave
    luz = Image.new('L', (W, H), 0)
    ImageDraw.Draw(luz).ellipse((380, -120, 820, 320), fill=40)
    from PIL import ImageFilter
    luz = luz.filter(ImageFilter.GaussianBlur(120))
    img.alpha_composite(Image.composite(Image.new('RGBA', (W, H), OURO + (255,)), Image.new('RGBA', (W, H), (0, 0, 0, 0)), luz))

    cw, ch = 300, 440
    cx, cy = (W - cw) // 2, (H - ch) // 2
    anel(img, (cx - 40, cy - 40, cx + cw + 40, cy + ch + 40), OURO + (60,), 1)
    anel(img, (cx - 18, cy - 18, cx + cw + 18, cy + ch + 18), OURO + (150,), 2)
    foto = Image.open(os.path.join(AQUI, 'fotos', 'hero.jpg')).convert('RGB')
    r = max(cw / foto.width, ch / foto.height)
    foto = foto.resize((round(foto.width * r), round(foto.height * r)), Image.LANCZOS)
    fx = (foto.width - cw) // 2
    foto = foto.crop((fx, 0, fx + cw, ch))
    img.paste(foto, (cx, cy), capsula(cw, ch))

    d = ImageDraw.Draw(img)
    fs = fonte(SERIF, 46); fp = fonte(SANS, 22); fb = fonte(SANS_B, 21)
    # esquerda: nome e profissão
    y = 220
    for linha in ['Francilene', 'Lima de Sousa']:
        d.text((64, y), linha, font=fs, fill=CLARO); y += 56
    d.text((66, y + 14), 'Hipnoterapeuta clínica', font=fp, fill=CLARO_SUAVE)
    # direita: frase, cidade e selo
    x = 800; larg = 340
    fr = fonte(SERIF, 32); y = 200
    for linha in quebra(d, 'Hipnose clínica para ansiedade e depressão', fr, larg):
        d.text((x, y), linha, font=fr, fill=CLARO); y += 42
    d.text((x, y + 14), 'Diadema/SP e online', font=fp, fill=CLARO_SUAVE)
    selo = 'Agende pelo WhatsApp'
    tw = d.textlength(selo, font=fb)
    sy = y + 70
    d.rounded_rectangle((x, sy, x + tw + 48, sy + 50), radius=25, fill=OURO)
    d.text((x + 24, sy + 25), selo, font=fb, fill=NOITE, anchor='lm')
    img.convert('RGB').save(os.path.join(SAIDA, 'og-image.jpg'), quality=86, optimize=True, progressive=True)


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
