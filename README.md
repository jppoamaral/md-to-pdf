# md-to-pdf

3 abordagens para converter Markdown em PDF.

## Scripts

| Script | Abordagem | Dependências |
|---|---|---|
| `files/md_to_pdf_html.py` | Python: markdown + WeasyPrint | `pip install markdown weasyprint` |
| `files/md_to_pdf_node.js` | Node.js: md-to-pdf (Puppeteer) | `npm install md-to-pdf` |
| `files/md_to_pdf_pandoc.py` | Python: Pandoc + Tectonic | `brew install pandoc tectonic` |

## Uso

```bash
# HTML/WeasyPrint
python md_to_pdf_html.py input.md output.pdf

# Node.js
node md_to_pdf_node.js input.md output.pdf

# Pandoc
python md_to_pdf_pandoc.py input.md output.pdf
```

Em todos os scripts, o segundo argumento (output) é opcional. Se omitido, gera o PDF com o mesmo nome do arquivo de entrada.
