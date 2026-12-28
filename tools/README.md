# Updating the archive

Each paper has one permanent directory under `docs/`. GitHub Pages serves the files in that directory directly from the main branch.

1. Pick a short, stable slug. Save the published PDF and its BibTeX entry in `docs/<slug>/` as `<slug>-v1.pdf` and `<slug>-v1.bib`.
2. Add `catalog/<slug>.json` using [the first record](../catalog/qubit-erasure.json) as an example. Use the actual byline, version, public record, review status and contributor statement. Check the PDF with `Get-FileHash` or `sha256sum` and enter its lowercase SHA-256 digest.
3. Run `python tools/build.py` from the repository root with Python 3.10 or later. This checks the PDF digest and rebuilds the index, individual pages, README and bibliography. No packages are required.
4. Preview with `python -m http.server 8000 --bind 127.0.0.1 --directory docs`. Check the abstract, PDFs and citations before committing the source and generated pages together.

For revisions, keep prior files intact, increment the version in the new filenames and catalog record, and update the date and checksum. Only include materials cleared for public release.

## Releases with verification files

When a paper is first published here, use the permanent article URL for `record` and the BibTeX URL. For a release with a public supplement, store `<slug>-v1-verification.zip` beside the PDF and add its lowercase digest as `verification_sha256`. The ZIP must contain a top-level `<slug>-v1/` folder with the same `CITATION.bib` and `output/pdf/<slug>.pdf`. If a short proof is released, also archive `<slug>-v1-short.pdf`, match it to `output/pdf/short-proof.pdf` in the ZIP and provide `short_sha256`. Increment each filename and folder together on revision.

Build the supplement from a clean directory containing only the approved materials. Verify the manifest and run the checks from a fresh extraction. The site builder checks the hashes, compares the bundled paper and citation, and rejects duplicate titles, records, PDF hashes or citation keys. After pushing, fetch the live page, PDF, citation and supplement and compare them with the committed files.
