import json
a=json.load(open('assembly-fingerprint-v274.json'));b=json.load(open('assembly-fingerprint-v275.json'));u,v=a['hash_by_object'],b['hash_by_object']
assert all(v[k]==x for k,x in u.items()) and set(v)-set(u)=={'V275 L actual aperture-rooted lower fibers','V275 R actual aperture-rooted lower fibers'}and a['actual_body_keys']==b['actual_body_keys']==49
json.dump({'all_original_independent_native_fingerprints_equal':len(u),'added_independent_objects':sorted(set(v)-set(u)),'existing_card_modifier_and_face_attribute_verified_separately':True,'body_keys_before_after':[49,49]},open('assembly-comparison-v275.json','w'),indent=2)
