# Evidence tools

Helper scripts for finding fit evidence in shop listings and adding it to `build/verified.json`. They are not part of the build: `build/build.py` only reads what they write. Run them with Python 3 from anywhere; paths to the catalogue are worked out from this folder. Keep shop downloads in a separate scratch folder, outside the repo, and run Python with `-I` when it reads them.

## Shop listings to findings

1. **Fetch titles:** `python -I tools/gen_titles.py urls.txt titles.json`. Polite (1.2 s per page), resumable, skips 404s, and stops on 403, 429 or 3 errors in a row. Sends the user agent `Claude-Code-Agent/1.0 (automated client acting for a user)`. Check the site's `robots.txt` first.
2. **Prep:** turn titles into mapper input, `{url: ["BRAND tempered glass for Model A / Model B", "Glass brand or empty"]}`. `gen_prep.py titles.json p.json` handles most English and European titles; write a small shop-specific prep when it doesn't. Use `SHOP` (empty brand) for unbranded glass, which only ever counts as weak.
3. **Map:** `python -I tools/hs_map.py p.json c.json` matches each listing's models to catalogue names and prints one row per model set, with sizes and groups.
4. **Find:** `python -I tools/gen_find.py c.json p.json titles.json "Shop name" NN.findings.json ["Model A,Model B" …]` writes findings. A named glass brand is strong when the models' sizes are within 0.6 mm (same group) or 0.2 mm (merging groups) and nothing marks them as separate; everything else is weak. Extra arguments drop mis-mapped model sets.
5. **Append:** `python -I tools/append.py --dry FINDINGS_DIR`, then without `--dry`. Adds new findings from every `*.findings.json` in the folder; never removes or edits existing ones.
6. **Check:** copy `data.json` aside first, then `python build/build.py` and `python -I tools/cmp.py old-data.json` to list merged, split and re-checked groups. `tools/comp_of.py "Model"` prints the strong components of a model's group.
7. **Publish:** `sh tools/publish.sh "Changes title" "Changes summary" "Commit subject" "Commit body"` rebuilds, exports the site data, updates the README counts, adds a Changes entry (a title of `-` skips it), commits and pushes to `main`, and waits for GitHub Pages.

## Structured sources

- **Mietubl:** `mie_crawl.py fk.json` reads Mietubl's compatible-model lists by glass id; `mie_prep.py fk.json p.json titles.json 6 6` keeps lists of up to 6 models (larger lists are universal-size glass, not fit evidence).

## New devices

`python -I tools/gen_gaps.py OUT_DIR` writes `phones-tablets.txt` and `wear-ereader-handheld.txt`: each brand's recent models and name style, for checking which new releases are missing. Add new models to `build/newmodels.py`, sizes to `build/sizes.json` and release sources to `build/newmodels-sources.json`.
