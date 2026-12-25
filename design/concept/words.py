"""Writes page.html: the design's words and style, with the privacy page and questions taken from the live site."""
import re
from pathlib import Path
R = Path(__file__).parent.parent.parent
main = lambda f: re.search(r"<main[^>]*>(.*)</main>", (R / f).read_text(), re.S)[1]
priv = re.sub(r"<!--.*?-->", "", main("privacy.html"), flags=re.S).replace('id="disclaimer"', 'id="p-disclaimer"')
faq = re.search(r'id="faq-title">Questions</h2>(.*?)</div>\s*</div>\s*</section>', (R / "index.html").read_text(), re.S)[1].replace('href="privacy.html"', 'href="#privacy"')
priv = re.sub(r'href="(?:\./)?"', 'href="#home"', priv)
t = (Path(__file__).parent / "words.html").read_text().replace("<!--PRIVACY-->", priv).replace("<!--FAQ-->", faq)
(Path(__file__).parent / "page.html").write_text(t)
