# Docking pipeline

**A day of reading several hundred structures in ChemDraw, down to one CSV.** 

Scripts from my first virtual screening campaign against fatty acid synthase, September 2025 to May 2026. The lab uses ChemDraw, Open Babel and AutoDock Vina.

This is what grouping compounds by chemical similarity looks like when you cannot compute chemical similarity, basically simple fingerprint similarities. 

## The workaround

Docking returned the hits as one combined SDF, and I needed to know which compounds shared a scaffold. The normal answer is a fingerprint and a Tanimoto score. Nothing on the machine could compute one.

ChemDraw does convert a structure to its systematic name, and names are compositional — `4-chlorobenzenesulfonamide` and `4-bromobenzenesulfonamide` differ by one substituent and share most of their characters. So names stand in for structures, and edit distance stands in for similarity.

Export as CDXML, pull the names out of the XML, group them by edit distance.

## Where it breaks

- **Names are not structures.** One character can separate two ring systems.
- **Spelling variants inflate similarity.** `sulfonamide` and `sulphonamide` score 92% — right answer, wrong reason.
- **Grouping is order-dependent.** A greedy single pass, not clustering. Shuffle the input, get different groups.
- **Reported similarity can fall below the threshold.** Members join on their distance to whichever name opened the group, then are scored against the longest name in it.
- **Nothing here measures binding.** It sorts a hit list for a human.

```console
$ python scripts/autogroup.py examples/example_names.txt out.csv 80

GroupID,Representative,Member,Similarity
1,4-chlorobenzenesulphonamide,4-chlorobenzenesulfonamide,92.59
1,4-chlorobenzenesulphonamide,4-bromobenzenesulfonamide,77.78
2,2-aminopyridine,2-aminopyridine,100.0
```

The bromo compound reads 77.78 against a threshold of 80 — the fourth failure above, in the wild. Thresholds are adjustable. 

## Contents

| Script | What it does |
| ------ | ------------ |
| `extract_names.ps1` | Names out of a ChemDraw CDXML export |
| `autogroup.py` | Groups names by edit distance, writes a CSV |
| `split_sdf.bat` | Splits a combined SDF into one file per molecule |
| `sdf_to_pdbqt.bat` | SDF to PDBQT for AutoDock Vina |
| `collect_selected.bat` | Copies a shortlist of PDBQT files out of a library |

Useful thresholds sit between 80 and 95.

## Requirements

`autogroup.py` needs Python 3.6 or later and nothing else — no third-party packages, including a hand-written Levenshtein distance, because the lab machine had no package manager. The batch scripts need Open Babel on PATH. The PowerShell script needs a CDXML export, not a binary CDX, and Windows PowerShell 5.1 or later.

## Data

No structures, receptor files or docking output — the library and the results belong to the lab. `examples/example_names.txt` holds seven invented names so the script runs for a stranger.

## What I would do differently

Morgan fingerprints and a Tanimoto score in RDKit: three lines, and it measures the thing the name string was standing in for all along. I did not have RDKit then, and the FASN work that followed uses it. The grouping is also quadratic with a pure-Python edit distance inside the loop — fine for a few hundred names, hopeless for a few thousand.

## Citing and reuse

MIT licensed, see `LICENSE`. `CITATION.cff` carries the metadata if you need to cite the scripts.

These are the tools, not the science. The screening results, the compounds they led to and the assays that followed belong to the sponsoring lab and are not mine to publish.
