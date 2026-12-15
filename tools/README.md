# Updating the archive

Each paper has one permanent directory under `docs/`. GitHub Pages serves the files in that directory directly from the main branch.

1. Pick a short, stable slug. Save the published PDF and its BibTeX entry in `docs/<slug>/` as `<slug>-v1.pdf` and `<slug>-v1.bib`.
2. Add `catalog/<slug>.json` using [the first record](../catalog/qubit-erasure.json) as an example. Use the actual byline, version, public record, review status and contributor statement. Check the PDF with `Get-FileHash` or `sha256sum` and enter its lowercase SHA-256 digest.
3. Run `python tools/build.py` from the repository root with Python 3.10 or later. This checks the PDF digest and rebuilds the index, individual pages, README and bibliography. No packages are required.
4. Preview with `python -m http.server 8000 --bind 127.0.0.1 --directory docs`. Check the abstract, PDFs and citations before committing the source and generated pages together.

For revisions, keep prior files intact, increment the version in the new filenames and catalog record, and update the date and checksum. Only include materials cleared for public release.
