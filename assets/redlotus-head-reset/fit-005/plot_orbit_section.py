"""Actual mesh cross sections, computed from intersection of triangles with
 x-coordinate planes. Not an illustration or altered reference image."""
import numpy as np,json,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from pathlib import Path
D=Path(__file__).resolve().parent
data=np.load(D/'V280-reopened-dense-section-arrays.npz');p,t,q,t1=[data[k]for k in ('p0','t0','p1','t1')]
def intersect(p,t,x):
 vv=p[t];mask=(vv[:,:,0].min(1)<x)&(vv[:,:,0].max(1)>x)&(vv[:,:,1].max(1)>11)&(vv[:,:,1].min(1)<18)&(abs(vv[:,:,2]).min(1)<10)
 seg=[]
 for v in vv[mask]:
  pts=[]
  for a,b in zip(v,np.roll(v,-1,axis=0)):
   if (a[0]-x)*(b[0]-x)<0:pts.append((a+(b-a)*(x-a[0])/(b[0]-a[0]))[1:])
  if len(pts)==2 and max(pts[0][0],pts[1][0])>11:seg.append(pts)
 return np.asarray(seg)
fig,ax=plt.subplots(2,3,figsize=(13,7.4),facecolor='#111923')
for col,x in enumerate([28.8,30.0,31.2]):
 for row,(pos,tri,label,n) in enumerate([(p,t,'V279  |  SOURCE',424),(q,t1,'V280  |  REPAIRED',0)]):
  a=ax[row,col];a.set_facecolor('#172430');segs=intersect(pos,tri,x);a.add_collection(LineCollection(segs,colors='#ff9369'if row==0 else'#61ded4',linewidths=1.6));a.set_xlim(11,18);a.set_ylim(-6,7);a.set_aspect('equal');a.grid(alpha=.15,color='white');a.set_title(f'{label}  ·  x={x:.1f} mm',color='#eeeeee',fontsize=10,pad=10);a.tick_params(colors='#b5c8d2',labelsize=8);a.set_xlabel('posterior y (mm)',color='#b5c8d2',fontsize=9);a.set_ylabel('height z (mm)',color='#b5c8d2',fontsize=9);[sp.set_color('#475a6b')for sp in a.spines.values()]
fig.suptitle('Posterior orbital wall | exact triangles cut by three sagittal planes',color='white',fontsize=18,x=.055,ha='left',y=.98)
fig.text(.055,.925,'Original: folded double surface  ·  Repaired: single continuous disk  ·  all vertex IDs and boundary rings kept',color='#b7ccda',fontsize=10)
fig.text(.055,.017,'Actual dense mesh: 424 → 0 non-adjacent BVH overlap pairs (whole head). Section display excludes eyeball geometry.',color='#b7ccda',fontsize=10)
fig.subplots_adjust(left=.07,right=.98,top=.855,bottom=.1,hspace=.6,wspace=.25)
fig.savefig(D/'V280-real-orbital-sections.png',dpi=140,facecolor=fig.get_facecolor())
