"""Build the static site and GitHub index with Python 3.10+."""
import hashlib
import json
import re
from datetime import date
from html import escape as esc
from pathlib import Path
from zipfile import ZipFile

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
    if "verification_sha256" in paper:
        archive = folder / f"{stem}-verification.zip"
        if hashlib.sha256(archive.read_bytes()).hexdigest() != paper["verification_sha256"]:
            raise ValueError(f"{archive.name} differs from the archived version")
        paper["zip_mb"] = f"{archive.stat().st_size/1_000_000:.1f}"
        with ZipFile(archive) as z:
            if z.read(f"{stem}/output/pdf/{slug}.pdf") != pdf:
                raise ValueError(f"{stem} verification file contains a different PDF")
            if z.read(f"{stem}/CITATION.bib").decode("utf-8").strip() != bib:
                raise ValueError(f"{stem} verification file contains a different citation")
            if slug == "three-arrivals":
                for app in ("explore", "decoder"):
                    html = z.read(f"{stem}/triple/{app}.html")
                    if (folder / f"{stem}-{app}.html").read_bytes() != html:
                        raise ValueError(f"{app} must match the verified copy in {archive.name}")
            if "short_sha256" in paper:
                short = (folder / f"{stem}-short.pdf").read_bytes()
                if (hashlib.sha256(short).hexdigest() != paper["short_sha256"]
                        or z.read(f"{stem}/output/pdf/short-proof.pdf") != short):
                    raise ValueError(f"Check the reading copy of {stem}")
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
    extra = ""
    if 'class="arrivals"' in main:
        extra = f'\n<link rel="stylesheet" href="{prefix}assets/arrivals.css">'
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
<link rel="stylesheet" href="{prefix}assets/style.css">{extra}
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


def arrival_figure():
    # Theorem 1 and Theorem 2 on page 3, and the decision table on page 6.
    rows = [
        ("Individual readouts", 1.5, 0.389275426958),
        ("Fixed partitions", 11/6, 0.361521222515),
        ("Biseparable effects", 1.856918821979, 0.360679627955),
        ("One stored qubit", 2.022706751339, 0.354945410422),
        ("Three levels", 2.116025403784, 0.350601068895),
    ]

    def panel(key, index, left, right, heading, note):
        points = []
        for i, row in enumerate(rows):
            value = row[index]
            percent = (value - left) / (right - left) * 100
            marker = " focus-row" if i == 3 else ""
            points.append(f"""
        <li class="reading{marker}"><span>{row[0]}</span><b>{value:.6f}</b>
          <span class="scale" aria-hidden="true"><i style="left:{percent:.4f}%"></i></span>
        </li>""")
        return f"""
    <div class="measure {key}">
      <p>{heading}</p>
      <ol>{''.join(points)}
      </ol>
      <div class="endpoints" aria-hidden="true"><span>{left:.2f}</span><span>{right:.2f}</span></div>
      <p class="note">{note}</p>
    </div>"""

    information = panel("info", 1, 1.45, 2.15, "Guaranteed Fisher information · Higher is better",
                        "One qubit gives 10.3% more information than finishing a pair and measuring the third signal separately.")
    error = panel("risk", 2, 0.35, 0.39, "Worst-case mean squared error · Lower is better",
                  "Optimizing the estimate for one triple cuts error by 8.82% with one qubit compared with individual readouts.")
    return f"""
  <figure class="arrivals" aria-label="Optimal performance for three accepted photons with ideal storage">
    <fieldset>
      <legend class="sr">Choose the quantity to optimize</legend>
      <input class="sr" id="information" type="radio" name="metric" checked>
      <label for="information">Information</label>
      <input class="sr" id="estimation" type="radio" name="metric">
      <label for="estimation">Estimation error</label>
      {information}{error}
    </fieldset>
  </figure>"""


def verification(p):
    stem = p["stem"]
    descriptions = "The ZIP contains the source and verification files for this version."
    first_check = ""
    if p["slug"] == "three-arrivals":
        descriptions = ("The ZIP contains the paper and its LaTeX source, the verification scripts, "
                        "certificate data, 20 OpenQASM programs and two offline calculators. "
                        "All test inputs are mathematical certificates or simulated examples.")
        first_check = """
  <p>For a first check, extract the ZIP, open its top-level folder and run the command below with Python 3.11. It verifies the four-page proof using the standard library. The README explains how to reproduce the remaining checks.</p>
  <pre><code>python -B -S checks/short_proof.py</code></pre>"""
    reading = short_hash = ""
    if "short_sha256" in p:
        short_hash = f"<dt>Four-page proof</dt><dd>{p['short_sha256']}</dd>"
        reading = f'<a href="{stem}-short.pdf">Four-page proof ↗</a>'
    return f"""
<section class="row" id="verification"><h2>Verification</h2><div>
  <p>{descriptions}</p>
  <div class="tools"><a href="{stem}-verification.zip" download>Download the ZIP ({p['zip_mb']} MB) ↓</a>{reading}</div>{first_check}
  <details><summary>SHA-256 checksums</summary>
    <dl><dt>Full paper</dt><dd>{p['sha256']}</dd>
    {short_hash}
    <dt>Verification ZIP</dt><dd>{p['verification_sha256']}</dd></dl>
  </details>
</div></section>"""


def entry(p, detail=False):
    slug = p["slug"]
    stem = p["stem"]
    link = "./" if detail else f"{slug}/"
    title = esc(p["title"])
    display = title
    if slug == "three-arrivals":
        first, subtitle = title.split(". ", 1)
        display = f'{first}<span class="sr">. </span><span class="subtitle">{subtitle}</span>'
    heading = f"<h1>{display}</h1>" if detail else f'<h2><a href="{link}">{display}</a></h2>'
    byline = f'<p class="author">{esc(p["byline"])}</p>' if detail or p["byline"] != NAME else ""
    graphic = figure() if slug == "qubit-erasure" else ""
    more = "" if detail else f'<a href="{link}#abstract">Abstract <span aria-hidden="true">→</span></a>'
    resource = f'<a href="{esc(p["record"])}">{esc(p["venue"].split()[0])} <span aria-hidden="true">↗</span></a>'
    if slug == "three-arrivals":
        graphic = arrival_figure()
        if detail and "short_sha256" in p:
            more = f'<a href="{stem}-short.pdf">Four-page proof</a>'
    if "verification_sha256" in p:
        resource = f'<a href="{link}#verification">Code, data &amp; circuits</a>'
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
      {resource}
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
        if slug == "three-arrivals":
            paragraphs = "".join(f"<p>{esc(t)}</p>" for t in p["abstract"].split("\n\n"))
            abstract = f"""
<section class="row" id="abstract"><h2>Abstract</h2><div class="abstract">{paragraphs}</div></section>
<section class="row"><h2>Reading guide</h2><div>
  <p><strong>Why keep a qubit?</strong> When the second photon arrives, the receiver makes a partial measurement. It keeps both a classical result and a qubit to measure with the third photon. <a class="inline" href="{stem}.pdf#page=4">See the receiver on page 4 ↗</a></p>
  <p><strong>Which measurement should we use?</strong> The design most sensitive to small changes in visibility can give a worse estimate from a single triple. One simpler measurement comes within 0.6% of both one-qubit optima. <a class="inline" href="{stem}.pdf#page=193">See the calculation on page 193 ↗</a></p>
  <p>The main text covers pages 1–11. The <a class="inline" href="{stem}.pdf#page=12">guide on page 12 ↗</a> links each result to its proof.</p>
  <div class="tools"><a href="{stem}-explore.html">Explore seven comparisons ↗</a><a href="{stem}-decoder.html">Try the 24-report decoder ↗</a></div>
</div></section>"""
        if "verification_sha256" in p:
            abstract += verification(p)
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
    for field in ("title", "record", "sha256", "bib"):
        seen = {}
        for p in papers:
            key = p[field].casefold()
            if field == "title":
                key = re.sub(r"[\W_]", "", key)
            if field == "record":
                key = key.rstrip("/")
            if field == "bib":
                key = key.split("{", 1)[1].split(",", 1)[0].strip()
            if key in seen:
                raise ValueError(f"Duplicate {field} in {seen[key]} and {p['slug']}")
            seen[key] = p["slug"]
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
        resources = [f"[PDF]({base}.pdf)"]
        if "short_sha256" in p:
            resources.append(f"[Four-page proof]({base}-short.pdf)")
        if "verification_sha256" in p:
            resources.append(f"[Source, code, data and circuits]({URL}{p['slug']}/{p['stem']}-verification.zip)")
        resources.extend([f'[Publication record]({p["record"]})', f'[BibTeX]({base}.bib)'])
        readme.extend([
            f'**{p["status"]} v{p["version"]}** · {p["when"]} · {p["venue"]} · {p["pages"]} pages',
            p["summary"],
            " · ".join(resources),
            p["credit"] + " " + p["review"]
        ])
    readme += ["---", f"[Corrections]({REPO}/issues) · [Archive maintenance](tools/README.md)"]
    write(ROOT / "README.md", "\n\n".join(readme))


if __name__ == "__main__":
    build()
