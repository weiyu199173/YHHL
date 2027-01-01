import json
a=json.load(open('assembly-fingerprint-v272.json'));b=json.load(open('assembly-fingerprint-v273.json'))
u,v=a['hash_by_object'],b['hash_by_object'];assert u==v and a['actual_body_keys']==48 and b['actual_body_keys']==49
json.dump({'unchanged_independent_objects':len(u),'all_other_object_native_fingerprints_exact':True,'body_keys_before_after':[48,49]},open('assembly-comparison-v273.json','w'),indent=2)
