import json
a=json.load(open('assembly-fingerprint-v267.json'));b=json.load(open('assembly-fingerprint-v268.json'))
old,new=a['hash_by_object'],b['hash_by_object'];assert set(old)==set(new) and a['actual_body_keys']==b['actual_body_keys']==47
changed=sorted(n for n in old if old[n]!=new[n]);assert len(changed)==4 and all(n.startswith('V244 native isolated')for n in changed)
json.dump({'unchanged_other_objects':len(old)-len(changed),'only_changed_material_assignments':changed,'all_objects_same_names':True},open('assembly-comparison-v268.json','w'),indent=2)
