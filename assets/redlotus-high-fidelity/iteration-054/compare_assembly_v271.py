import json
a=json.load(open('assembly-fingerprint-v270.json'));b=json.load(open('assembly-fingerprint-v271.json'))
u,v=a['hash_by_object'],b['hash_by_object'];study=json.load(open('rounded-v67-study-v271.json'))['objects'];names=set(study)|{x['original_fiber_name']for x in study.values()if 'original_fiber_name'in x};assert set(u)==set(v) and a['actual_body_keys']==b['actual_body_keys']==47
changed={n for n in u if u[n]!=v[n]};assert changed==names
json.dump({'unchanged_other_objects':len(u)-len(changed),'changed_native_hair_objects':len(changed),'all_other_object_native_fingerprints_exact':True,'actual_changed_objects':sorted(changed)},open('assembly-comparison-v271.json','w'),indent=2)
