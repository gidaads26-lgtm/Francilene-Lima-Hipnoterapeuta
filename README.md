# Site de Francilene Lima de Sousa, Hipnoterapeuta Clínica

Site institucional de uma página: Diadema/SP e online.

## Pastas

- `site/`: o que vai para a hospedagem. Suba todos os arquivos desta pasta para a raiz do domínio.
  - `index.html`: o site inteiro (CSS, JavaScript e fotos já embutidos).
  - `og-image.jpg`: imagem que aparece quando o link é compartilhado no WhatsApp e nas redes.
  - `apple-touch-icon.png` e `favicon-32.png`: ícones do site.
- `fonte/`: o que você edita.
  - `build.py`: dados da profissional (WhatsApp, Instagram, endereço, domínio, depoimentos, fotos).
  - `template.html`: estrutura e textos de todas as seções.
  - `gerar_imagens.py`: gera a imagem de compartilhamento e os ícones.
  - `fotos/`: fotos usadas no site (e os originais).

## Publicar na Vercel

O arquivo `vercel.json` na raiz já diz à Vercel que o site publicado é a pasta `site/`. Basta importar o repositório (preset "Other") e publicar. Cada push na branch `main` gera uma nova publicação.

## Como atualizar

Precisa de Python 3 com a biblioteca Pillow (`pip install pillow`).

1. Edite os dados no topo de `fonte/build.py` ou os textos em `fonte/template.html`.
2. Rode `python3 fonte/build.py`.
3. Suba de novo o conteúdo da pasta `site/`.

### Quando tiver o domínio

Em `build.py`, preencha `DOMINIO = 'https://www.seudominio.com.br'` e rode o build. Isso ativa o link canonical e deixa a imagem de compartilhamento com endereço completo, que o WhatsApp exige. Se trocar a `og-image.jpg` depois de publicada, aumente o número em `?v=4` (por exemplo, para `?v=5`) em `build.py`, para o WhatsApp buscar a nova.

### Fotos do consultório

Coloque fotos verticais em `fonte/fotos/` (até 1000px de largura) e liste em `FOTOS_CONSULTORIO`, no `build.py`, com um texto descritivo para cada uma. Com duas ou mais, o site mostra as duas primeiras em cápsulas sobrepostas; com nenhuma, aparece o aviso "Fotos do consultório em breve".

### Depoimentos

Só reais e com autorização por escrito. Preencha a lista `DEPOIMENTOS` (até 3). Com a lista vazia, a seção não aparece. A foto é opcional; sem ela, aparece a inicial do nome.

### Google Meu Negócio

Preencha `GOOGLE_NEGOCIO` com o link do perfil. Enquanto estiver vazio, o ícone do rodapé abre uma busca no Google Maps.

### Fontes da imagem de compartilhamento

O site usa Marcellus e Urbanist do Google Fonts. Os arquivos dessas fontes já estão em `fonte/fontes/` (licença OFL, que permite redistribuir), e a `og-image.jpg` sai com elas.
