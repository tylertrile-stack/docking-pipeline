"""
Group compound names by string similarity.

Context: this was written when the only tools available were ChemDraw,
Open Babel and AutoDock Vina. With no cheminformatics library on hand, the
compound names exported from ChemDraw were used as a proxy for structural
similarity -- IUPAC names are compositional, so two molecules that share a
scaffold usually share long substrings in their names.

That proxy is the whole idea and also the whole limitation. See the README.

Pure standard library on purpose: the lab machine had no package manager.

Usage:
    python autogroup.py compound_text.txt grouped_compounds.csv [threshold]
"""

import sys
import csv


def normalize(text):
    return " ".join(text.lower().strip().split())


def levenshtein(a, b):
    """Edit distance. Written out rather than imported: no packages available."""
    n, m = len(a), len(b)
    if n == 0:
        return m
    if m == 0:
        return n

    prev = list(range(m + 1))
    for i in range(1, n + 1):
        cur = [i] + [0] * m
        for j in range(1, m + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
        prev = cur
    return prev[m]


def similarity(a, b):
    """Percent similarity, 100 means identical."""
    longest = max(len(a), len(b))
    if longest == 0:
        return 100.0
    return round((1.0 - levenshtein(a, b) / longest) * 100.0, 2)


def read_names(path):
    """Read one name per line, drop blanks, drop exact duplicates, keep order."""
    seen, names = set(), []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            name = line.strip()
            if name and name not in seen:
                seen.add(name)
                names.append(name)
    return names


def group(names, threshold):
    """
    Greedy single-pass grouping.

    Each unassigned name opens a group, and every later unassigned name joins
    it if it is at least `threshold` percent similar to the name that opened
    the group. This is order-dependent: shuffling the input can change the
    grouping. It is not a clustering algorithm and does not pretend to be.
    """
    norm = [normalize(n) for n in names]
    used = [False] * len(names)
    groups = []

    for i in range(len(names)):
        if used[i]:
            continue
        members = [i]
        used[i] = True
        for j in range(i + 1, len(names)):
            if not used[j] and similarity(norm[i], norm[j]) >= threshold:
                members.append(j)
                used[j] = True
        groups.append(members)

    return groups, norm


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    in_path = sys.argv[1]
    out_path = sys.argv[2]
    threshold = float(sys.argv[3]) if len(sys.argv) > 3 else 80.0

    names = read_names(in_path)
    groups, norm = group(names, threshold)

    with open(out_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["GroupID", "Representative", "Member", "Similarity"])

        for gid, members in enumerate(groups, start=1):
            # the longest name in the group stands in for it: longer IUPAC
            # names carry more substituents, so they describe the group better
            rep = max((names[i] for i in members), key=len)
            rep_norm = normalize(rep)
            for i in members:
                # recomputed against the representative, not against the name
                # that opened the group, so this can fall below the threshold
                writer.writerow([gid, rep, names[i], similarity(rep_norm, norm[i])])

    print(f"names in: {len(names)}")
    print(f"groups:   {len(groups)}  (threshold {threshold})")
    print(f"written:  {out_path}")


if __name__ == "__main__":
    main()
