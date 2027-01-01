import json
a=json.load(open('assembly-fingerprint-v275.json'));b=json.load(open('assembly-fingerprint-v276.json'));u,v=a['hash_by_object'],b['hash_by_object']
assert set(u)==set(v) and a['actual_body_keys']==b['actual_body_keys']==49
expected={'V267 natural groomed brow L','V267 natural groomed brow R'};changed={k for k in u if u[k]!=v[k]}
assert changed==expected,changed
json.dump({'all_other_independent_native_fingerprints_equal':len(u)-2,'changed_existing_brow_objects':sorted(changed),'body_keys_before_after':[49,49]},open('assembly-comparison-v276.json','w'),indent=2)
