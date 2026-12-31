import json, pathlib, numpy as np
R=pathlib.Path.cwd();a=json.loads((R/'face-surface-v240-grid.json').read_text());b=json.loads((R/'face-surface-v243-grid.json').read_text())
# Several fixed coordinate probes in same units and actual evaluated geometry.
sites={'upper_malar_x40_z135':(40,135),'upper_malar_x50_z140':(50,140),'submalar_x50_z110':(50,110),'submalar_x40_z105':(40,105),'nose_tip_x0_z125':(0,125),'nose_bridge_x0_z150':(0,150),'alar_x10_z125':(10,125),'chin_center_x0_z65':(0,65),'chin_center_x0_z70':(0,70),'chin_side_x20_z65':(20,65)}
out={}
for name,(x,z) in sites.items():
 u=a[str(z)].get(str(x));v=b[str(z)].get(str(x))
 if u is not None and v is not None:out[name]={'parent_front_surface_y_mm':u[0],'candidate_front_surface_y_mm':v[0],'difference_mm_positive_away_from_front':round(v[0]-u[0],2)}
res={'baseline':'V240','candidate':'V243','measurements':'actual evaluated mesh BVH ray hits at fixed x/z millimeter grid, not landmarks or facial recognition','fixed_coordinate_test_probes':out}
(R/'face-surface-comparison-v243.json').write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
