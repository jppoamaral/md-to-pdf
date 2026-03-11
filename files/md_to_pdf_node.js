/**
 * Approach 3: Markdown → PDF via Node.js (md-to-pdf)
 * Uses: md-to-pdf  (which internally uses Puppeteer / headless Chrome)
 *
 * Install dependencies:
 *   npm install md-to-pdf
 *
 * Usage:
 *   node md_to_pdf_node.js input.md output.pdf
 *   node md_to_pdf_node.js input.md              # outputs input.pdf
 */

const { mdToPdf } = require("md-to-pdf");
const path = require("path");
const fs = require("fs");

// ── Stylesheet injected into the headless browser page ───────────────────────
const CSS = `
  body {
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
    line-height: 1.7;
    color: #1a1a1a;
    max-width: 860px;
    margin: 0 auto;
    padding: 20px 40px;
  }
  h1, h2, h3, h4, h5, h6 {
    font-weight: 600;
    margin-top: 1.5em;
    margin-bottom: 0.4em;
    color: #111;
  }
  h1 { font-size: 2em;   border-bottom: 2px solid #e1e4e8; padding-bottom: 8px; }
  h2 { font-size: 1.5em; border-bottom: 1px solid #eaecef; padding-bottom: 6px; }
  h3 { font-size: 1.2em; }
  p  { margin: 0.6em 0; }
  a  { color: #0366d6; }
  code {
    font-family: "SFMono-Regular", "Courier New", monospace;
    font-size: 85%;
    background: #f6f8fa;
    border: 1px solid #d1d5da;
    border-radius: 3px;
    padding: 2px 5px;
  }
  pre {
    background: #f6f8fa;
    border: 1px solid #d1d5da;
    border-left: 4px solid #0366d6;
    border-radius: 6px;
    padding: 14px 18px;
    overflow: auto;
    font-size: 85%;
    line-height: 1.45;
  }
  pre code { background: none; border: none; padding: 0; }
  blockquote {
    margin: 0;
    padding: 0 1em;
    color: #6a737d;
    border-left: 4px solid #dfe2e5;
  }
  table {
    border-collapse: collapse;
    width: 100%;
    margin: 1em 0;
  }
  th, td { border: 1px solid #dfe2e5; padding: 8px 13px; }
  th     { background: #f6f8fa; font-weight: 600; }
  tr:nth-child(even) { background: #f6f8fa; }
  img    { max-width: 100%; }
  hr     { border: none; border-top: 1px solid #e1e4e8; margin: 24px 0; }
  ul, ol { padding-left: 2em; }
  li     { margin: 0.3em 0; }

  /* Syntax highlighting (GitHub-like) */
  .hljs-keyword   { color: #d73a49; }
  .hljs-string    { color: #032f62; }
  .hljs-comment   { color: #6a737d; font-style: italic; }
  .hljs-number    { color: #005cc5; }
  .hljs-function  { color: #6f42c1; }
  .hljs-title     { color: #6f42c1; }
  .hljs-built_in  { color: #005cc5; }
`;

// ── PDF launch / render options ───────────────────────────────────────────────
const PDF_OPTIONS = {
  format: "A4",
  margin: { top: "2.5cm", bottom: "2.5cm", left: "2cm", right: "2cm" },
  printBackground: true,
  displayHeaderFooter: true,
  headerTemplate: `<div style="font-size:9px; color:#aaa; width:100%; text-align:center; padding-top:4px;"></div>`,
  footerTemplate: `
    <div style="font-size:9px; color:#aaa; width:100%; text-align:center; padding-bottom:4px;">
      Page <span class="pageNumber"></span> of <span class="totalPages"></span>
    </div>`,
};

// ── Main conversion function ──────────────────────────────────────────────────
async function convert(mdPath, pdfPath) {
  if (!fs.existsSync(mdPath)) {
    console.error(`❌  Input file not found: ${mdPath}`);
    process.exit(1);
  }

  console.log(`Converting: ${mdPath} → ${pdfPath}`);

  const pdf = await mdToPdf(
    { path: mdPath },
    {
      dest: pdfPath,
      css: CSS,
      pdf_options: PDF_OPTIONS,
      // md-to-pdf uses marked under the hood; pass marked options here:
      marked_options: {
        gfm: true,       // GitHub-Flavoured Markdown
        breaks: false,   // Require two spaces for line break
      },
      // Highlight code blocks with highlight.js
      highlight_style: "github",
      launch_options: {
        args: ["--no-sandbox", "--disable-setuid-sandbox"], // needed in some Linux envs
      },
    }
  );

  if (pdf) {
    console.log(`✅  PDF written to: ${pdfPath}`);
  } else {
    console.error("❌  Conversion failed — mdToPdf returned null.");
    process.exit(1);
  }
}

// ── CLI entry-point ───────────────────────────────────────────────────────────
const args = process.argv.slice(2);
if (args.length < 1) {
  console.log("Usage: node md_to_pdf_node.js <input.md> [output.pdf]");
  process.exit(1);
}

const mdFile  = args[0];
const pdfFile = args[1] ?? path.join(
  path.dirname(mdFile),
  path.basename(mdFile, path.extname(mdFile)) + ".pdf"
);

convert(mdFile, pdfFile).catch((err) => {
  console.error("❌  Error:", err.message);
  process.exit(1);
});
