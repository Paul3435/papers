"""Build the static site and GitHub index with Python 3.10+."""
import hashlib
import json
from datetime import date
from html import escape as esc
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
URL = "https://paul3435.github.io/papers/"
REPO = "https://github.com/Paul3435/papers"
NAME = "Paul Michel Börjesson Sesma"


def write(path, text):
    lines = (line.rstrip() for line in text.strip().splitlines())
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def load_record(file):
    paper = json.loads(file.read_text(encoding="utf-8"))
    slug = file.stem
    folder = DOCS / slug
    stem = f'{slug}-v{paper["version"]}'
    pdf = (folder / f"{stem}.pdf").read_bytes()
    if hashlib.sha256(pdf).hexdigest() != paper["sha256"]:
        raise ValueError(f"{stem}.pdf differs from the archived version")
    bib = (folder / f"{stem}.bib").read_text(encoding="utf-8").strip()
    if paper["title"] not in bib or paper["record"] not in bib:
        raise ValueError(f"Check the title and URL in {stem}.bib")
    stamp = date.fromisoformat(paper["date"])
    return dict(paper, slug=slug, stem=stem, bib=bib,
                when=f"{stamp.day} {stamp:%B %Y}", byline=", ".join(paper["authors"]))


def page(title, description, main, paper=None, featured=None):
    prefix = "../" if paper else "./"
    canonical = URL + (paper["slug"] + "/" if paper else "")
    cover = paper or featured
    preview = ""
    if cover and (DOCS / cover["slug"] / "preview.png").is_file():
        preview = f"""<meta property="og:image" content="{URL}{cover['slug']}/preview.png">
<meta property="og:image:alt" content="{esc(cover['title'])}">
<meta name="twitter:card" content="summary_large_image">"""
    metadata = ""
    if paper:
        tags = [("title", paper["title"])]
        tags.extend(("author", name) for name in paper["authors"])
        tags.extend([("publication_date", paper["date"].replace("-", "/")),
                     ("pdf_url", canonical + paper["stem"] + ".pdf"),
                     ("abstract_html_url", canonical)])
        metadata = "\n".join(f'<meta name="citation_{key}" content="{esc(value)}">' for key, value in tags)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{canonical}">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="{'article' if paper else 'website'}">
{preview}
{metadata}
<link rel="icon" href="{prefix}assets/mark.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}assets/style.css">
<script defer src="{prefix}assets/site.js"></script>
</head>
<body>
<header>
  <a class="brand" href="{prefix}"><img width="39" height="39" src="{prefix}assets/mark.svg" alt="">{NAME}</a>
  <nav aria-label="Research">
    <a class="home" href="{prefix}">Papers</a>
    <a href="{prefix}papers.bib" download>Bibliography <span aria-hidden="true">↓</span></a>
    <a href="{REPO}">GitHub <span aria-hidden="true">↗</span></a>
  </nav>
</header>
<main>{main}</main>
<footer><span>{NAME}</span><a href="{REPO}/issues/new">Suggest a correction <span aria-hidden="true">↗</span></a></footer>
</body>
</html>"""


def figure():
    return """
<figure class="qubits">
  <div class="plot">
    <canvas width="920" height="920" aria-label="1,071 payload qubits arranged in 63 curved rows around 84 label qubits." role="img"></canvas>
    <noscript>Six logical qubits use 63 groups of 17 sites and six groups of 14 label sites.</noscript>
  </div>
  <figcaption>
    <div class="legend"><span>1,071 payload</span><span>84 label</span></div>
    <div class="experiment" hidden>
      <span role="status" aria-live="polite">1,155 physical qubits</span>
      <button type="button" class="sample" title="Give each site an independent 50% chance of erasure">Sample 50% loss</button>
      <button type="button" class="reset" hidden>Reset</button>
    </div>
  </figcaption>
</figure>"""


def entry(p, detail=False):
    slug = p["slug"]
    stem = p["stem"]
    link = "./" if detail else f"{slug}/"
    title = esc(p["title"])
    heading = f"<h1>{title}</h1>" if detail else f'<h2><a href="{link}">{title}</a></h2>'
    byline = f'<p class="author">{esc(p["byline"])}</p>' if detail or p["byline"] != NAME else ""
    graphic = figure() if slug == "qubit-erasure" else ""
    more = "" if detail else f'<a href="{link}#abstract">Abstract <span aria-hidden="true">→</span></a>'
    lead = esc(p["summary"])
    intro = f"""
<section class="spread{' illustrated' if graphic else ''}">
  <div class="text">
    <div class="kicker">{esc(p["subject"])} <span>/</span> {esc(p["status"])} v{p["version"]}</div>
    {heading}
    {byline}
    <p class="meta"><time datetime="{p["date"]}">{p["when"]}</time> · {esc(p["venue"])} · {p["pages"]} pages</p>
    <p class="lead">{lead}</p>
    <div class="actions">
      <a class="primary" href="{link}{stem}.pdf">Read PDF <span aria-hidden="true">↗</span></a>
      {more}
      <a href="{esc(p["record"])}">{esc(p["venue"].split()[0])} <span aria-hidden="true">↗</span></a>
      <a href="{link}#citation">Cite</a>
    </div>
  </div>
  {graphic}
</section>"""
    abstract = ""
    if detail:
        abstract = f"""
<section class="row" id="abstract"><h2>Abstract</h2><p class="abstract">{esc(p["abstract"])}</p></section>"""
        if slug == "qubit-erasure":
            abstract += f"""
<section class="row"><h2>Six logical qubits</h2><div>
  <p>The diagram shows one encoding. Each of 63 groups has 17 sites, and each of six label bits uses 14 sites. That gives 1,071 + 84 = 1,155 physical qubits.</p>
  <p>Sampling loss gives each site a 50% chance of being erased independently. Faded dots mark erased sites. The diagram shows one loss pattern. The paper’s fidelity score averages over all patterns and measures how well entanglement survives decoding.</p>
  <a class="inline" href="{stem}.pdf#page=11">Read the comparison on page 11 ↗</a>
</div></section>"""
    credits = f"""
<section class="row credits"><h2>Contributions</h2><div>
  <p>{esc(p["credit"])}</p><p>{esc(p["review"])}</p>
</div></section>"""
    citation = ""
    if detail:
        citation = f"""
<section class="row" id="citation"><h2>Citation</h2><div>
  <p>{esc(p["byline"])} ({p["date"][:4]}). <em>{title}</em>. {esc(p["venue"])}, v{p["version"]}.</p>
  <div class="tools"><button id="copy" hidden>Copy BibTeX</button><a href="{stem}.bib" download>Download .bib ↓</a><span role="status" id="feedback"></span></div>
  <pre><code>{esc(p["bib"])}</code></pre>
</div></section>"""
    return f'<article>{intro}{abstract}{credits}{citation}</article>'


def build():
    papers = [load_record(f) for f in (ROOT / "catalog").glob("*.json")]
    papers.sort(key=lambda p: p["date"], reverse=True)
    index = '<h1 class="sr">Papers</h1>' + "".join(entry(p) for p in papers)
    write(DOCS / "index.html", page(f"Papers · {NAME}", f"Preprints, full texts and citations from {NAME}.", index, featured=papers[0]))
    bibliography = "\n\n".join(p["bib"] for p in papers)
    write(DOCS / "papers.bib", bibliography)
    write(ROOT / "CITATIONS.bib", bibliography)
    readme = [f"# {NAME} · Papers", f"[Research archive]({URL}) · [Bibliography](CITATIONS.bib)"]
    for p in papers:
        detail = page(p["title"], p["summary"], entry(p, True), p)
        write(DOCS / p["slug"] / "index.html", detail)
        base = f'docs/{p["slug"]}/{p["stem"]}'
        readme.append(f'## [{p["title"]}]({URL}{p["slug"]}/)')
        if p["slug"] == "qubit-erasure":
            readme.append(f'<a href="{URL}qubit-erasure/"><img align="right" width="195" alt="1,071 payload and 84 label qubits" src="docs/qubit-erasure/sites.png"></a>')
        readme.extend([
            f'**{p["status"]} v{p["version"]}** · {p["when"]} · {p["venue"]} · {p["pages"]} pages',
            p["summary"],
            f'[PDF]({base}.pdf) · [Publication record]({p["record"]}) · [BibTeX]({base}.bib)',
            p["credit"] + " " + p["review"]
        ])
    readme += ["---", f"[Corrections]({REPO}/issues) · [Archive maintenance](tools/README.md)"]
    write(ROOT / "README.md", "\n\n".join(readme))


if __name__ == "__main__":
    build()
