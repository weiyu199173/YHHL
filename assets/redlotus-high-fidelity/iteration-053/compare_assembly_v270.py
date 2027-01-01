import json
a=json.load(open('assembly-fingerprint-v269.json'));b=json.load(open('assembly-fingerprint-v270.json'))
u,v=a['hash_by_object'],b['hash_by_object'];study=json.load(open('v67-native-repair-study-v270.json'))['objects'];names=set(study)|{x['fiber_name']for x in study.values()if 'fiber_name'in x};assert set(u)==set(v) and a['actual_body_keys']==b['actual_body_keys']==47
changed={n for n in u if u[n]!=v[n]};assert changed.issubset(names) and len(changed)>=12
json.dump({'unchanged_other_objects':len(u)-len(changed),'changed_native_hair_objects':len(changed),'all_other_object_native_fingerprints_exact':True,'actual_changed_objects':sorted(changed)},open('assembly-comparison-v270.json','w'),indent=2)
