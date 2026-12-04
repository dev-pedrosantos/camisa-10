# Camisa 10 — Landing Page (Demonstração ELIL AI)

Landing page premium para a Escola de Futebol Camisa 10 (Pirassununga – SP).

## Como executar

Abra `index.html` no navegador ou sirva a pasta localmente:

```bash
# Python
python -m http.server 8080

# Node (se disponível)
npx --yes serve -l 8080
```

Acesse: `http://localhost:8080`

## WhatsApp

Edite `js/config.js`:

```js
WHATSAPP_NUMBER: "5516999999999", // apenas dígitos, com DDI
```

Com o campo vazio, os CTAs abrem o aviso demonstrativo (sem número presumido).

## Assets

| Pasta | Conteúdo |
| --- | --- |
| `assets/brand/` | Escudo SVG, favicon, referência Instagram |
| `assets/images/` | Hero, institucional, conversão e galeria |

Substitua as imagens mantendo os mesmos nomes de arquivo.

## Publicação

Envie a pasta do projeto para qualquer hospedagem estática (Netlify, Vercel, Cloudflare Pages, S3, etc.). Não há backend.

Meta `robots` está como `noindex, nofollow` (demonstração comercial).

## Instagram oficial

https://www.instagram.com/c10pirassununga/
