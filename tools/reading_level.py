"""reading_level.py

Measures reading grade on every page. The brief's ceiling is grade 6, and a
page over it is a defect, not a matter of taste.

The measurement is the Flesch-Kincaid grade formula, unchanged. Code blocks,
tables and navigation are stripped first, or you measure the code instead of
the teaching. The only thing added here is the exit code, so a page that drifts
over the ceiling fails the build instead of printing a number nobody reads.

    python3 tools/reading_level.py index.html "bands/*/*.html"
"""

import re, sys, glob

CEILING = 6.0

def syll(w):
    w = re.sub(r'[^a-z]', '', w.lower())
    if not w: return 0
    w = re.sub(r'e$', '', w) or w
    return max(1, len(re.findall(r'[aeiouy]+', w)))

args = sys.argv[1:] or ["*.html", "bands/*/*.html"]
tw = ts = ty = 0
over = []
seen = set()
for f in sorted(sum((glob.glob(a) for a in args), [])):
    s = open(f, encoding="utf-8").read()
    # bands/band-NN/index.html is a byte-for-byte copy of the page beside it,
    # kept for the host's clean URLs. Measuring it twice would flatter the
    # overall figure and hide a page that had drifted over the ceiling.
    fingerprint = hash(s)
    if fingerprint in seen:
        continue
    seen.add(fingerprint)
    s = re.sub(r'<(script|style|svg|pre|nav|thead)\b.*?</\1>', '', s, flags=re.S)
    s = re.sub(r'<table\b.*?</table>', '', s, flags=re.S)
    txt = re.sub(r'<[^>]+>', ' ', s)
    txt = re.sub(r'&[a-z#0-9]+;', ' ', txt)
    sents = [x for x in re.split(r'[.!?:;]+', txt) if len(x.split()) > 2]
    words = re.findall(r"[A-Za-z][A-Za-z'-]*", txt)
    if not sents or not words: continue
    y = sum(syll(w) for w in words)
    g = 0.39*len(words)/len(sents) + 11.8*y/len(words) - 15.59
    flag = "" if g <= CEILING else "   OVER THE CEILING"
    print("%-30s grade %4.1f  %5d words%s" % (f.split('/')[-1], g, len(words), flag))
    if g > CEILING: over.append(f)
    tw += len(words); ts += len(sents); ty += y

if not tw:
    print("No pages matched. That is a vacuous pass, so it fails.")
    sys.exit(1)

print("ALL grade %.1f  %d words" % (0.39*tw/ts + 11.8*ty/tw - 15.59, tw))
if over:
    print("\n%d page(s) over grade %.0f: %s" % (len(over), CEILING, ", ".join(over)))
    sys.exit(1)
