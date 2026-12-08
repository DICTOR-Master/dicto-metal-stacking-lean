# Check that every theorem stated in Challenge.lean is stated word for word in Solution.lean (same names, same
# hypotheses, same conclusions, whitespace aside; each statement runs from `theorem` to the `:= by` that ends its
# line), that the theorem names are those of comparator.json, and that the definitions of Challenge.lean are copied
# verbatim into Solution.lean: the whole block from `namespace` to `-- END DEFINITIONS`, in one piece. If Challenge.lean
# has no such block, it must contain no definitions at all.
# Usage: python3 scripts/compare_statements.py Challenge.lean Solution.lean comparator.json
import json, re, sys
ch, so, cfg = sys.argv[1], sys.argv[2], sys.argv[3]
norm = lambda t: ' '.join(t.split())
def theorems(text, label):
    out = {}
    for m in re.finditer(r'^theorem (\S+)(.*?):= by[ \t]*$', text, re.S | re.M):
        out[m.group(1)] = norm(m.group(0))
    starts = len(re.findall(r'^theorem ', text, re.M))
    if starts != len(out):
        print(f'{label}: {starts} theorems, but {len(out)} statements ending in ":= by"')
        return out, 1
    return out, 0
C, S = open(ch).read(), open(so).read()
ns = re.search(r'^namespace (\S+)', C, re.M).group(1)
(tc, b1), (ts, b2) = theorems(C, 'Challenge.lean'), theorems(S, 'Solution.lean')
bad = b1 + b2
for n, t in tc.items():
    if ts.get(n) != t:
        bad += 1; print('THEOREM DIFFERS OR MISSING IN Solution.lean:', n)
want = sorted(json.load(open(cfg))['theorem_names'])
have = sorted(ns + '.' + n for n in tc)
if want != have:
    bad += 1; print('comparator.json theorem_names', want, 'differ from the theorems of Challenge.lean', have)
DEF = r'^\s*(?:@\[[^\]]*\]\s*)?(?:noncomputable |private |protected )*(def|abbrev|structure|inductive|class|instance)\b.*$'
ndefs = 0
if '-- END DEFINITIONS' in C:
    block = C[C.index('namespace ' + ns):C.index('-- END DEFINITIONS')]
    ndefs = len(re.findall(DEF, block, re.M))
    if block not in S:
        bad += 1; print('DEFINITIONS BLOCK OF Challenge.lean IS NOT A VERBATIM COPY IN Solution.lean')
    rest = C[C.index('-- END DEFINITIONS'):]
else:
    rest = C
for m in re.finditer(DEF, rest, re.M):
    bad += 1; print('DEFINITION OUTSIDE THE DEFINITIONS BLOCK OF Challenge.lean:', m.group(0).strip())
print('theorems', len(tc), 'definitions', ndefs)
print('FINAL ok' if bad == 0 else 'FINAL FAIL (%d)' % bad)
