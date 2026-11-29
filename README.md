# Visto Pela Última Vez / Last Seen

No cinema, na televisão, na internet ou em sonhos. Memórias cinematográficas e não só.

Site oficial: https://visto-pela-ultima-vez.netlify.app/ (publicado automaticamente pelo Netlify a cada alteração neste repositório).

## Como o site é gerado

As páginas HTML são geradas pelo script `_fonte/build_site2.py` a partir de:

- `_fonte/textos-squarespace.json` — textos em português (vindos do antigo site no Squarespace);
- `_fonte/letterboxd-criticas.json` — críticas do Letterboxd (versões inglesas);
- `_fonte/en_extra/` — traduções inglesas feitas à parte (`<slug>.html`), excertos e títulos ingleses (`meta.json`).

Para regenerar: `python3 _fonte/build_site2.py _fonte/textos-squarespace.json _fonte/letterboxd-criticas.json . _fonte/en_extra`

## Publicar um texto novo

1. O texto (PT e EN) fica na pasta do filme no computador do João.
2. Acrescenta-se o texto aos dados em `_fonte/`, com data, excerto e capa (`assets/img/capas/<slug>.webp`).
3. Regenera-se o site, faz-se commit e push para `main`; o Netlify publica sozinho.

A pasta `_fonte/` não é servida no site (ver `_redirects`).
