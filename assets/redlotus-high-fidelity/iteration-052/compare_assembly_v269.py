import json
a=json.load(open('assembly-fingerprint-v268.json'));b=json.load(open('assembly-fingerprint-v269.json'))
u,v=a['hash_by_object'],b['hash_by_object'];names={x['object']for x in json.load(open('crown-volume-study-v269.json'))['actual_changed_objects']};assert set(u)==set(v) and a['actual_body_keys']==b['actual_body_keys']==47
changed={n for n in u if u[n]!=v[n]};assert changed.issubset(names) and len(changed)>70
json.dump({'unchanged_other_objects':len(u)-len(changed),'changed_native_hair_objects':len(changed),'all_other_object_native_fingerprints_exact':True,'actual_changed_objects':sorted(changed)},open('assembly-comparison-v269.json','w'),indent=2)
