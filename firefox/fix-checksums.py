# Beacon (MIT): clear per-file cargo checksums of vendored crates the HaikuPorts
# patchset edits (recipe PATCH() does this for every crate; we do only these).
import json, sys, os
root = sys.argv[1]
for c in sys.argv[2:]:
    p = os.path.join(root, 'third_party/rust', c, '.cargo-checksum.json')
    d = json.load(open(p)); d['files'] = {}
    json.dump(d, open(p, 'w')); print('cleared', c)
