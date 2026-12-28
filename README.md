# Docking pipeline

**A day of reading several hundred structures in ChemDraw, down to one CSV.**

Scripts from my first virtual screening campaign against fatty acid synthase,
September 2025 to May 2026. The constraint is the interesting part: the lab
had ChemDraw, Open Babel and AutoDock Vina, and nothing else. No Schrödinger,
no RDKit, no package manager on the machine.

This is what grouping compounds by chemical similarity looks like when you
cannot compute chemical similarity.

---

## The problem

Docking returned the hits as one combined SDF. Before carrying anything
forward I had to see which compounds shared a scaffold — which were the same
idea with a different halogen, and which were different chemistry.

The normal answer is a structural fingerprint and a Tanimoto score. Nothing on
the machine could compute one. The alternative was opening the combined SDF
and reading the structures by eye: most of a day, and worthless if
interrupted.

## The workaround

ChemDraw converts a structure to its systematic name. Systematic names are
compositional — `4-chlorobenzenesulfonamide` and `4-bromobenzenesulfonamide`
differ by one substituent and share most of their characters. So names can
stand in for structures, and edit distance can stand in for similarity.

Convert everything to names, export as CDXML, pull the names out of the XML,
group them by edit distance, read the groups.

## Where the proxy breaks

It is a proxy, and the failures are the reason this is a stopgap rather than
a method.

**Names are not structures.** One character can separate two ring systems.
Two molecules with the same scaffold can be named from different parent
hydrides and share almost nothing.

**Spelling variants inflate similarity.** `sulfonamide` and `sulphonamide`
score 92% and land in one group — right answer, wrong reason.

**Grouping is order-dependent.** Each unassigned name opens a group; later
names join if they are close enough to the opener. Shuffle the input, get
different groups. A greedy single pass, not clustering.

**Reported similarity can fall below the threshold.** Members are admitted on
their distance to whichever name opened the group, then scored against the
longest name in it. The example below shows it.

**Nothing here measures binding.** This sorts a hit list for a human. It says
nothing about affinity.

## What it looks like

```
$ python scripts/autogroup.py examples/example_names.txt out.csv 80

GroupID,Representative,Member,Similarity
1,4-chlorobenzenesulphonamide,4-chlorobenzenesulfonamide,92.59
1,4-chlorobenzenesulphonamide,4-bromobenzenesulfonamide,77.78
1,4-chlorobenzenesulphonamide,4-chlorobenzenesulphonamide,100.0
2,2-aminopyridine,2-aminopyridine,100.0
```

The bromo compound reads 77.78 against a threshold of 80. It is in the group
because it was close enough to the name that opened it.

## Contents

| Script | What it does |
| --- | --- |
| `scripts/extract_names.ps1` | Pulls compound names out of a ChemDraw CDXML export |
| `scripts/autogroup.py` | Groups names by edit distance, writes a CSV |
| `scripts/split_sdf.bat` | Splits a combined SDF into one file per molecule |
| `scripts/sdf_to_pdbqt.bat` | Converts SDF to PDBQT for AutoDock Vina |
| `scripts/collect_selected.bat` | Copies a shortlist of PDBQT files out of a library |

`autogroup.py` imports nothing outside the standard library, including a
hand-written Levenshtein distance. The machine had no way to install
packages.

## Running it

```bash
python scripts/autogroup.py compound_text.txt grouped_compounds.csv 80
```

Useful thresholds sit between 80 and 95. Lower pulls unrelated chemistry
together; higher splits halogen series apart. Write each threshold to its own
file and compare.

The batch scripts need Open Babel on PATH. The PowerShell script needs a
CDXML export, not a binary CDX.

## Data

No structures, receptor files or docking output are included — the library
and the results belong to the lab. `examples/example_names.txt` holds seven
invented names so the script runs for a stranger.

## What I would do differently

Morgan fingerprints and a Tanimoto score in RDKit, which is what the name
string was standing in for all along. Three lines, and it measures the thing
I actually wanted.

I did not have RDKit then. I do now, and the FASN work that followed uses it.
This is the version of the problem I could solve with what was on the
machine, which is most of why I kept it.

The grouping is also quadratic, with a pure-Python edit distance inside the
loop. Fine for a few hundred names, hopeless for a few thousand.
