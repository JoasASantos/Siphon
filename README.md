# Siphon

**Extract. Convert. Distill.** — Universal content-to-Markdown converter.

Siphon converts virtually any content source into clean, readable Markdown. Built for developers, pentesters, appsec professionals, and anyone who needs to extract structured text from the web or documents.

## Supported Formats

| Format | Extensions | Engine |
|--------|-----------|--------|
| Web Pages | URLs (http/https) | Playwright (JS rendering) |
| HTML | `.html`, `.htm` | BeautifulSoup + Markdownify |
| PDF | `.pdf` | PyMuPDF4LLM |
| Word | `.docx` | python-docx |
| Excel | `.xlsx` | openpyxl |
| PowerPoint | `.pptx` | python-pptx |
| CSV/TSV | `.csv`, `.tsv` | stdlib csv |
| JSON/JSONL | `.json`, `.jsonl` | stdlib json |
| XML | `.xml`, `.svg`, `.rss` | stdlib xml |
| YAML | `.yaml`, `.yml` | PyYAML |
| EPUB | `.epub` | ebooklib |
| Images (OCR) | `.png`, `.jpg`, `.gif`, etc. | Tesseract |

## Installation

```bash
# Core (HTML, CSV, JSON, XML)
pip install -e .

# With web scraping (Playwright)
pip install -e ".[web]"
playwright install chromium

# With PDF support
pip install -e ".[pdf]"

# With document support (DOCX, XLSX, PPTX, EPUB)
pip install -e ".[docs]"

# Everything
pip install -e ".[all]"
```

## Usage

```bash
# Convert a web page
siphon https://example.com

# Convert a PDF and save to file
siphon report.pdf -o report.md

# Convert CSV to markdown table
siphon data.csv

# Convert DOCX
siphon document.docx -o document.md

# Web page without JavaScript (fast mode)
siphon https://simple-page.com --no-js

# Custom headers (useful for authenticated scraping)
siphon https://api.example.com --headers '{"Authorization": "Bearer token123"}'

# Strip images and links (text-only)
siphon https://example.com --clean

# Force a specific type
siphon mystery-file -t pdf

# List supported formats
siphon --list-formats dummy

# Longer timeout for slow pages
siphon https://heavy-spa.com --timeout 60
```

## CLI Reference

```
Usage: siphon [OPTIONS] SOURCE

  Siphon — Extract. Convert. Distill.

Options:
  -o, --output PATH    Output file path (default: stdout)
  -t, --type TEXT      Force input type (pdf, docx, html, csv, web, etc.)
  --js / --no-js       Enable/disable JavaScript rendering for web pages
  --headers TEXT       Custom HTTP headers as JSON string
  --timeout INTEGER    Web page load timeout in seconds (default: 30)
  --clean              Strip images and links (text-only markdown)
  --list-formats       List all supported formats and exit
  --version            Show version
  -h, --help           Show help message
```

## Use Cases

- **Web Scraping**: Convert any website to clean markdown for LLM processing
- **Pentesting**: Extract and document web application content during assessments
- **AppSec**: Convert security reports (PDF/DOCX) to markdown for tracking
- **Documentation**: Batch-convert legacy docs to markdown
- **Data Analysis**: Turn spreadsheets and CSVs into readable markdown tables
- **Research**: Extract text from academic PDFs and EPUBs

## License

MIT
