import numpy as np,trimesh
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter
from pathlib import Path
m=trimesh.load('boot-reference.glb',force='scene').geometry['upper'].copy();m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[1,0,0]));print('boot upper',m.bounds)
def hits(xy,center):
 origins=np.column_stack([xy,np.full(len(xy),.30)]);dirs=np.tile([0.,0.,-1.],(len(xy),1));F=np.zeros((len(xy),3));good=np.zeros(len(xy),bool)
 for a in range(7):
  ids=np.flatnonzero(~good)
  if len(ids)==0:break
  p,i,tri=m.ray.intersects_location(origins[ids],dirs[ids],multiple_hits=False);F[ids[i]]=p;good[ids[i]]=True;r=np.flatnonzero(~good);origins[r,:2]=center+.88*(origins[r,:2]-center)
 return F,good
# user reference metallic toe cap lies flush across front upper; surface rays avoid separate floating blob
outline=np.array([[-.028,-.153],[-.041,-.142],[-.043,-.117],[-.039,-.100],[-.020,-.106],[0,-.108],[.021,-.106],[.039,-.100],[.043,-.117],[.041,-.142],[.028,-.153],[0,-.163]])
def make_patch(name,O):
 P=np.vstack([O,O[0]]);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t/=t[-1];poly=CubicSpline(t,P,axis=0,bc_type='periodic')(np.linspace(0,1,72,endpoint=False));center=poly.mean(0);n=len(poly);arr=np.vstack([center[None,:]]+[center+(poly-center)*k for k in np.linspace(.125,1,8)]);points,good=hits(arr,center);assert np.all(good),(name,good.sum(),len(good));# Smooth sampled toe curvature around angular contour, avoid intersections with the base boot.
 ring=points[1:,2].reshape(8,n); smooth=gaussian_filter(ring,sigma=(.55,1.4),mode=('nearest','wrap'));ring[:]=np.maximum(ring,smooth);points[:,2]+=.0052
 f=[[0,1+i,1+(i+1)%n] for i in range(n)]
 for k in range(7):
  a=1+k*n;b=a+n
  for i in range(n):f.append([a+i,b+i,b+(i+1)%n,a+(i+1)%n])
 normals=np.array([np.cross(points[x[1]]-points[x[0]],points[x[2]]-points[x[0]]) for x in f]);
 if normals.mean(0)[2]<0:f=[x[::-1] for x in f]
 with open(name+'.obj','w') as o:
  for p in points:o.write('v %.7f %.7f %.7f\n'%tuple(p))
  for x in f:o.write('f '+' '.join(str(i+1) for i in x)+'\n')
 print(name,points.min(0),points.max(0));return points
make_patch('boot-toe-fit',outline)
V=np.array([[-.023,-.091],[.023,-.091],[.027,-.075],[.022,-.048],[.018,-.018],[-.018,-.018],[-.022,-.048],[-.027,-.075]])
make_patch('boot-vamp-fit',V)
# place lace paths onto actual curved upper surface, not in the air. independently edible visual lace objects
p=np.array([(x,y) for y in [-.087,-.074,-.061,-.048,-.033] for x in [-.018,.018]]);q,g=hits(p,np.array([0,-.066]));assert np.all(g);q[:,2]+=.0080
s=[]
for j in range(len(q)):
 x,y,z=q[j];s.append(f'lace_eyelet_{j} = torus(.0028,.00065,segs=48) | rot(28,0,0) | move({x:.6f},{y:.6f},{z:.6f}) | mat("dark metal",color="#545F65",metallic=.87,roughness=.35)')
for j in range(4):
 for k in (0,1):
  a=q[j*2+k];b=q[(j+1)*2+1-k];mid=(a+b)/2;mid[2]+=.0012
  pts=[tuple(round(float(z),6) for z in t) for t in (a,mid,b)];s.append(f'lace_band_{j}_{k} = tube(spline({pts},n=8),r=.0016) | mat("red woven fabric",color="#8E152A",roughness=.65)')
Path('boot-fit-laces.pipe').write_text('\n'.join(s)+'\n')
