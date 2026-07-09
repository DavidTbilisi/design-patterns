#!/usr/bin/env python3
"""Verify the playground's generated Java compiles, runs, AND behaves as frozen.

Extracts the pattern models, member parser, and emitter from
pattern-playground.html via node — same single-source-of-truth trick as
pattern_mcp_server.py — then renders every variant the UI can emit for a
fully-wired canonical graph:

    abstract roles + concrete-example skin  ×  all 23 patterns  =  46 files

Each file is assembled exactly like genPatternCode() (header, imports,
class Main demo first, then one class per role) and executed with the JDK
single-file source launcher (java <file>.java). The stdout of each run is
compared against tests/codegen-golden.json — the behavior frozen from the
original hand-written templates before the phase-3 patterns-as-models
migration (DESIGN.md). Regenerate the golden file only on a deliberate
behavior change.

Usage:  python3 tools/verify_codegen_java.py        exit 0 = all green
Needs:  node + a JDK (11+) on PATH.
"""
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "pattern-playground.html"
GOLDEN = ROOT / "tests" / "codegen-golden.json"

_NODE_RENDER = r"""
const fs=require('fs');
const src=fs.readFileSync(process.argv[1],'utf8');
function cut(startRe,endRe){
  const s=src.search(startRe); if(s<0) throw new Error('start marker missing: '+startRe);
  const e=src.slice(s).search(endRe); if(e<0) throw new Error('end marker missing: '+endRe);
  return src.slice(s,s+e);
}
const data    =cut(/const VERBS = \[/, /\/\* =+\s*\n\s*STATE/);
const parser  =cut(/const VIS_MAP=/, /\/\* strings in node\.members/);
const patterns=cut(/function ident\(s\)/, /\/\* Tiny Java highlighter/);
const emitter =cut(/\/\* ---------- the ONE emitter/, /\/\* thin wrappers/);
const render=`
const out=[];
for(const p of PATTERNS){
  if(!PATTERN_MODELS[p.id]) throw new Error(p.id+' has no PATTERN_MODELS entry');
  for(const variant of ['abstract','concrete']){
    const ex=variant==='concrete'?EXAMPLES[p.id]:null;
    if(variant==='concrete' && !ex) continue;
    const N={};
    p.roles.forEach(([r])=>{ N[r]=ident(ex&&ex.map[r]?ex.map[r][0]:r); });
    const pm=instantiatePattern(p.id, N, ex&&ex.renames);
    const parts=[
      '// '+p.name+' ('+variant+') — emitted from PATTERN_MODELS, verified by verify_codegen_java.py',
      'import java.util.*;\\nimport java.util.stream.*;',
      pm.demoText,
    ];
    for(const role of pm.order) parts.push(emitClass(pm.classes[role]));
    out.push({id:p.id, variant, code:parts.join('\\n\\n')});
  }
}
JSON.stringify(out);
`;
console.log(eval(data+'\n'+parser+'\n'+patterns+'\n'+emitter+'\n'+render));
"""


def render_variants():
    r = subprocess.run(["node", "-e", _NODE_RENDER, str(HTML)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"node extraction failed:\n{r.stderr}")
    return json.loads(r.stdout)


def run_one(tmp, v):
    f = Path(tmp) / f"{v['id']}_{v['variant']}.java"
    f.write_text(v["code"], encoding="utf-8")
    r = subprocess.run(["java", str(f)], capture_output=True, text=True, timeout=120)
    return v, r


def main():
    golden = json.loads(GOLDEN.read_text()) if GOLDEN.exists() else {}
    variants = render_variants()
    fails = 0
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=8) as pool:
        for v, r in pool.map(lambda v: run_one(tmp, v), variants):
            key = f"{v['id']}_{v['variant']}"
            ok = r.returncode == 0 and r.stdout.strip() != ""
            frozen = golden.get(key)
            behaves = frozen is None or r.stdout == frozen
            mark = "✓" if ok and behaves else "✗"
            detail = ("runs, output matches golden" if ok and behaves and frozen is not None
                      else "runs (no golden entry)" if ok and frozen is None
                      else "OUTPUT DRIFTED from golden" if ok else "FAILED to run")
            print(f"{mark} {v['id']:<16} {v['variant']:<9} {detail}")
            if not (ok and behaves):
                fails += 1
                if not ok:
                    print("  --- java stderr ---")
                    print("  " + "\n  ".join(r.stderr.strip().splitlines()[:15]))
                else:
                    print(f"  expected: {frozen!r:.120}")
                    print(f"  got:      {r.stdout!r:.120}")
    print(f"\n{len(variants) - fails}/{len(variants)} variants compile, run, and match the frozen behavior")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
