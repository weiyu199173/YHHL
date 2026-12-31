#!/usr/bin/env python3
"""Original Red Lotus avatar concept, reproducible in Blender 4.3+.
Blender -b -t 6 -P build_avatar.py -- /absolute/output
"""
import bpy, math, json, struct, sys, os
from mathutils import Vector, Quaternion
from pathlib import Path
from math import sin,cos,pi
OUT=Path(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '.').resolve()
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

# Rendering materials: intentionally low number and no external textures.
def material(name,rgba,metal=0,rough=.45,em=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*rgba,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*rgba,1)
    p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
    if em:
        p.inputs['Emission Color'].default_value=(*rgba,1); p.inputs['Emission Strength'].default_value=em
    return m
M=[]
def addmat(*a): M.append(material(*a)); return len(M)-1
SKIN=addmat('01 porcelain / warm skin',(.50,.252,.188),0,.47)
SUIT=addmat('02 graphite textile',(.025,.031,.041),.12,.5)
ARMOR=addmat('03 satin obsidian',(.046,.051,.065),.48,.31)
RED=addmat('04 oxblood lacquer',(.37,.015,.023),.43,.29)
RIM=addmat('05 luminous crimson enamel',(.66,.026,.041),.35,.3,.27)
METAL=addmat('06 brushed titanium',(.48,.49,.53),.73,.3)
HAIR=addmat('07 dark auburn',(.031,.010,.012),.05,.47)
HAIR2=addmat('08 warm auburn highlight',(.075,.022,.03),.07,.43)
EYE=addmat('09 pearl sclera',(.60,.52,.48),.03,.38)
IRIS=addmat('10 garnet iris',(.060,.031,.024),.04,.3)
DARK=addmat('11 deep ink',(.009,.008,.012),0,.39)
LIP=addmat('12 muted rose',(.225,.048,.043),0,.47)
CYAN=addmat('13 soft cyan status light',(.012,.64,.73),.22,.35,1.4)
V=[];F=[];FM=[];FS=[];W=[]; MORPH={}
def add(v,f,m,b,s=True):
    n=len(V); V.extend([tuple(x) for x in v])
    F.extend([tuple(n+j for j in x) for x in f]); FM.extend([m]*len(f)); FS.extend([s]*len(f))
    W.extend([b]*len(v) if isinstance(b,str) else b); return list(range(n,len(V)))
def ring_mesh(rings,m,b,n=24,cap=True,flat=False,weight_fn=None):
    # Rings: (center, axis1 vector scaled, axis2 vector scaled).
    v=[Vector(c)+Vector(a)*cos(2*pi*i/n)+Vector(d)*sin(2*pi*i/n) for c,a,d in rings for i in range(n)]
    f=[]
    for j in range(len(rings)-1):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    if cap:
        f += [tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))]
    weights=[weight_fn(p) for p in v] if weight_fn else b
    return add(v,f,m,weights,not flat)
def profile(rows,m,b,n=28,weight_fn=None):
    return ring_mesh([((cx,cy,z),(rx,0,0),(0,ry,0)) for z,cx,cy,rx,ry in rows],m,b,n,weight_fn=weight_fn)
def ell(c,r,m,b,n=24,k=12):
    c=Vector(c); v=[c+Vector((0,0,-r[2]))]
    for j in range(1,k):
        a=-pi/2+pi*j/k
        v += [c+Vector((r[0]*cos(a)*cos(2*pi*i/n),r[1]*cos(a)*sin(2*pi*i/n),r[2]*sin(a))) for i in range(n)]
    v.append(c+Vector((0,0,r[2]))); f=[]
    for i in range(n): f.append((0,1+(i+1)%n,1+i))
    for j in range(k-2):
        for i in range(n): f.append((1+j*n+i,1+j*n+(i+1)%n,1+(j+1)*n+(i+1)%n,1+(j+1)*n+i))
    for i in range(n): f.append((len(v)-1,1+(k-2)*n+i,1+(k-2)*n+(i+1)%n))
    return add(v,f,m,b)
def limb(a,d,sections,m,b,n=18,axis=(0,1,0),flat=False):
    a,d=Vector(a),Vector(d); q=(d-a).normalized(); x=Vector(axis); x=(x-q*x.dot(q)).normalized(); y=q.cross(x).normalized()
    return ring_mesh([(a+(d-a)*t,x*rx,y*ry) for t,rx,ry in sections],m,b,n,flat=flat)
def tube(points,r,m,b,n=8,ratios=None,cap=True):
    pts=[Vector(x) for x in points]; rings=[]
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        a=t.cross(Vector((0,0,1)))
        if a.length<.08: a=t.cross(Vector((0,1,0)))
        a.normalize(); d=t.cross(a).normalized()
        k=ratios[i] if ratios else 1
        rings.append((p,a*r*k,d*r*k))
    return ring_mesh(rings,m,b,n,cap)
def sweep(a,d,m,b,r1,r2,ns=20):
    return limb(a,d,[(0,r1*.85,r1*.85),(.08,r1,r1),(.7,r2,r2),(.94,r2*.7,r2*.7),(1,.0005,.0005)],m,b,ns)
def plate(coords, depth,m,b):
    # plate projected along Y, enough thickness to avoid paper silhouette
    n=len(coords); v=list(coords)+[(x,y+depth,z) for x,y,z in coords]
    f=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return add(v,f,m,b,False)
def torus_x(x,y,z,R,r,m,b,arc=(0,2*pi),n=36):
    p=[(x,y+R*cos(arc[0]+(arc[1]-arc[0])*i/n),z+R*sin(arc[0]+(arc[1]-arc[0])*i/n)) for i in range(n+1)]
    return tube(p,r,m,b,8)
# Rig in T pose. Height 1.76 m.
bones={}
def bone(n,h,t,p=None,deform=True): bones[n]=(h,t,p,deform)
bone('hips',(0,0,.92),(0,0,1.005))
bone('spine',(0,0,1.005),(0,0,1.14),'hips')
bone('chest',(0,0,1.14),(0,0,1.275),'spine')
bone('upperChest',(0,0,1.275),(0,0,1.365),'chest')
bone('neck',(0,0,1.365),(0,0,1.468),'upperChest')
bone('head',(0,0,1.468),(0,0,1.72),'neck')
bone('hairRoot',(0,.07,1.69),(0,.14,1.71),'head')
bone('hairTail',(0,.14,1.71),(.02,.20,1.49),'hairRoot')
bone('jaw',(0,-.005,1.485),(0,-.04,1.445),'head')
for s,S in [(1,'left'),(-1,'right')]:
    bone(S+'Eye',(s*.036,-.074,1.604),(s*.036,-.105,1.604),'head')
    bone(S+'Shoulder',(s*.035,0,1.345),(s*.188,0,1.345),'upperChest')
    bone(S+'UpperArm',(s*.188,0,1.345),(s*.444,0,1.345),S+'Shoulder')
    bone(S+'LowerArm',(s*.444,0,1.345),(s*.665,0,1.345),S+'UpperArm')
    bone(S+'Hand',(s*.665,0,1.345),(s*.746,0,1.345),S+'LowerArm')
    for f,y,l in [('Index',-.032,.078),('Middle',-.01,.088),('Ring',.013,.082),('Little',.032,.065)]:
        x=.735
        for i,seg in enumerate(['Proximal','Intermediate','Distal']):
            p=S+'Hand' if i==0 else S+f+['Proximal','Intermediate','Distal'][i-1]
            a=x+l*[0,.45,.76][i]; d=x+l*[.45,.76,1][i]
            bone(S+f+seg,(s*a,y,1.345),(s*d,y,1.345),p)
    bone(S+'ThumbMetacarpal',(s*.674,-.025,1.345),(s*.709,-.059,1.336),S+'Hand')
    bone(S+'ThumbProximal',(s*.709,-.059,1.336),(s*.739,-.067,1.329),S+'ThumbMetacarpal')
    bone(S+'ThumbDistal',(s*.739,-.067,1.329),(s*.756,-.069,1.327),S+'ThumbProximal')
    bone(S+'UpperLeg',(s*.093,0,.94),(s*.095,0,.53),'hips')
    bone(S+'LowerLeg',(s*.095,0,.53),(s*.098,0,.118),S+'UpperLeg')
    bone(S+'Foot',(s*.098,0,.118),(s*.098,-.125,.052),S+'LowerLeg')
    bone(S+'Toes',(s*.098,-.125,.052),(s*.098,-.19,.047),S+'Foot')
# Torso: sculpted soft suit with weights blended across trunk.
def trunk_weight(p):
    z=p.z
    if z<.99:return 'hips'
    if z<1.07:
        u=(z-.99)/.08;return {'hips':1-u,'spine':u}
    if z<1.15:return 'spine'
    if z<1.21:
        u=(z-1.15)/.06;return {'spine':1-u,'chest':u}
    if z<1.29:return 'chest'
    if z<1.34:
        u=(z-1.29)/.05;return {'chest':1-u,'upperChest':u}
    return 'upperChest'
profile([(.86,0,.015,.116,.070),(.91,0,.012,.155,.093),(.98,0,.005,.153,.092),(1.04,0,.008,.135,.081),(1.10,0,.007,.126,.077),(1.17,0,.002,.144,.093),(1.25,0,.003,.169,.105),(1.31,0,.005,.164,.089),(1.352,0,.005,.177,.074),(1.38,0,.003,.14,.061),(1.394,0,0,.058,.048)],RED,'hips',36,weight_fn=trunk_weight)
# Reference high black collar with twin round silver collar pods.
profile([(1.365,0,0,.073,.06),(1.389,0,0,.075,.059),(1.418,0,0,.059,.052),(1.452,0,0,.054,.048),(1.462,0,0,.053,.046)],ARMOR,'neck')
for z in (1.386,1.408,1.432):
    tube([(x,-.052*cos(t)-.004,z) for x,t in [(-.051,-pi/2),(-.036,-pi/4),(0,0),(.036,pi/4),(.051,pi/2)]],.0023,SUIT,'neck')
profile([(1.453,0,0,.041,.039),(1.462,0,.001,.043,.04),(1.489,0,.001,.047,.041)],SKIN,'neck')
for side in (-1,1):
    x=side*.059
    limb((x,-.035,1.384),(x,-.071,1.384),[(0,.030,.032),(.34,.036,.037),(.79,.036,.037),(1,.031,.031)],METAL,'upperChest',24,axis=(1,0,0))
    limb((x,-.069,1.384),(x,-.079,1.384),[(0,.027,.029),(1,.023,.025)],DARK,'upperChest',24,axis=(1,0,0))
    tube([(x+.022*cos(t),-.08,1.384+.023*sin(t)) for t in [2*pi*i/32 for i in range(33)]],.0027,RIM,'upperChest',8)
for z in (1.419,1.438): 
    ell((0,-.052,z),(.011,.007,.010),METAL,'neck',16,8)
    ell((0,-.058,z),(.006,.003,.006),DARK,'neck',12,6)
# Reference red sculpted jacket panels, dark central closure and harness.
for s in (-1,1):
    c=[(s*.014,-.109,1.31),(s*.079,-.098,1.338),(s*.144,-.075,1.317),(s*.153,-.076,1.285),(s*.145,-.095,1.224),(s*.083,-.111,1.189),(s*.016,-.10,1.21)]
    plate(c,.018,RED,'chest')
    # dark ribbed edge from shoulder to waist, red lacquer visible centrally
    tube([(s*.125,-.07,1.347),(s*.151,-.083,1.305),(s*.152,-.091,1.254),(s*.128,-.087,1.185),(s*.113,-.081,1.11),(s*.13,-.06,1.049)],.010,SUIT,'chest',10)
    tube([(s*.121,-.084,1.342),(s*.144,-.099,1.30),(s*.146,-.104,1.26)],.003,METAL,'chest',8)
    tube([(s*.036,-.113,1.28),(s*.095,-.112,1.263),(s*.115,-.100,1.245)],.0023,RIM,'chest')
    # short silver coupler on diagonal harness
    a=(s*.105,-.095,1.316); d=(s*.063,-.119,1.284)
    limb(a,d,[(0,.012,.013),(.18,.016,.016),(.82,.016,.016),(1,.012,.013)],METAL,'chest',18)
    tube([(s*.143,-.083,1.342),(s*.133,-.096,1.328),(s*.105,-.099,1.316),(s*.063,-.119,1.284),(s*.045,-.117,1.248)],.0045,ARMOR,'chest')
    # side panel continues into lower torso, with outline.
    plate([(s*.137,-.062,1.19),(s*.121,-.062,1.14),(s*.118,-.059,1.075),(s*.145,-.055,1.032),(s*.109,-.081,1.044),(s*.101,-.085,1.116),(s*.107,-.085,1.177)],.012,ARMOR,'spine')
    tube([(s*.145,.007,1.315),(s*.151,.043,1.27),(s*.12,.072,1.23),(s*.10,.066,1.13)],.003,SUIT,'chest')
# zipper center line
plate([(-.013,-.109,1.34),(.013,-.109,1.34),(.013,-.119,1.22),(.015,-.096,1.078),(-.015,-.096,1.078),(-.013,-.119,1.22)],.012,DARK,'chest')
for z in [1.15+i*.009 for i in range(23)]:
    y=-.12 if z>1.19 else -.095
    tube([(-.008,y,z),(.008,y,z)],.0017,METAL,'chest',6)
# detachable-looking waist/cognition badges only, not a functional mechanism
plate([(-.046,-.086,1.176),(.046,-.086,1.176),(.065,-.098,1.071),(.045,-.105,1.026),(-.045,-.105,1.026),(-.065,-.098,1.071)],.018,ARMOR,'spine')
for rad in (.012,.022):
    tube([(rad*cos(t),-.11,1.106+rad*sin(t)) for t in [2*pi*i/28 for i in range(29)]],.0018,RIM,'spine',6)
ell((0,-.111,1.105),(.004,.002,.004),CYAN,'spine',12,6)
profile([(1.007,0,.006,.146,.091),(1.02,0,.006,.148,.093),(1.044,0,.006,.143,.088),(1.051,0,.006,.138,.084)],ARMOR,'hips',36)
plate([(-.043,-.099,1.045),(.043,-.099,1.045),(.034,-.109,1.005),(-.034,-.109,1.005)],.014,METAL,'hips')
plate([(-.027,-.114,1.037),(.027,-.114,1.037),(.017,-.12,1.016),(-.017,-.12,1.016)],.008,ARMOR,'hips')
for s in (-1,1):
    plate([(s*.064,-.085,1.041),(s*.145,-.056,1.038),(s*.159,-.049,.969),(s*.107,-.079,.964),(s*.069,-.091,.981)],.02,ARMOR,'hips')
    plate([(s*.078,-.096,1.029),(s*.13,-.073,1.027),(s*.137,-.075,.991),(s*.09,-.099,.99)],.009,RED,'hips')
    tube([(s*.156,-.043,1.037),(s*.165,-.017,.983),(s*.154,.042,.985)],.008,ARMOR,'hips')
    # diagonal black strap across red upper legs is attached to upper leg below
    tube([(s*.133,-.071,.892),(s*.092,-.092,.861),(s*.05,-.067,.84)],.010,SUIT,('left' if s==1 else 'right')+'UpperLeg',9)
# Back: visible narrow segmented graphic spine and black ribbed harness.
plate([(-.104,.09,1.31),(-.121,.08,1.235),(-.056,.095,1.151),(-.041,.091,1.035),(.041,.091,1.035),(.056,.095,1.151),(.121,.08,1.235),(.104,.09,1.31),(0,.087,1.345)],-.014,ARMOR,'chest')
for z in [1.05+i*.024 for i in range(12)]:
    y=.101 if z>1.14 else .095
    profile([(z-.007,0,y,.031,.013),(z+.007,0,y,.029,.013)],ARMOR,'chest' if z>1.18 else 'spine',12)
    tube([(-.024,y+.013,z),(.024,y+.013,z)],.0023,METAL,'chest' if z>1.18 else 'spine',6)
for s in (-1,1):
    tube([(s*.121,.073,1.345),(s*.14,.080,1.29),(s*.116,.094,1.22),(s*.078,.088,1.14),(s*.077,.082,1.051)],.009,SUIT,'chest')
    for z in (1.32,1.29,1.26,1.23):tube([(s*.103,.096,z),(s*.139,.093,z)],.0032,ARMOR,'chest',6)
ell((0,.119,1.233),(.016,.006,.016),CYAN,'chest',22,10)
# legs and footwear
for s,S in [(1,'left'),(-1,'right')]:
    t=S+'UpperLeg'; u=S+'LowerLeg'; ft=S+'Foot'; toes=S+'Toes'
    x=s*.094
    profile([(.51,x,0,.052,.05),(.56,x,.006,.062,.059),(.66,x,.007,.075,.076),(.76,x,.005,.079,.082),(.86,x,.006,.085,.084),(.93,x,.013,.084,.078),(.95,x,.017,.065,.06)],RED,t,26)
    profile([(.59,x,-.014,.065,.058),(.65,x,-.015,.077,.069),(.81,x,-.008,.084,.081),(.865,x,-.003,.082,.084)],RED,t,26)
    plate([(x-s*.041,-.078,.81),(x+s*.038,-.078,.81),(x+s*.034,-.086,.70),(x+s*.015,-.087,.63),(x-s*.014,-.089,.66)],.010,RED,t)
    tube([(x+s*.04,-.089,.805),(x+s*.044,-.085,.735),(x+s*.024,-.09,.665)],.0021,METAL,t)
    # narrow side-brace appearance
    tube([(x+s*.055,-.045,.845),(x+s*.077,-.012,.78),(x+s*.069,-.012,.65),(x+s*.044,-.022,.59)],.009,ARMOR,t)
    tube([(x+s*.073,-.024,.78),(x+s*.066,-.022,.65)],.003,METAL,t)
    ell((x,-.014,.53),(.063,.062,.066),SUIT,u,20,10)
    plate([(x-.052,-.047,.567),(x-.038,-.075,.58),(x+.038,-.075,.58),(x+.052,-.047,.567),(x+.04,-.076,.515),(x,-.088,.492),(x-.04,-.076,.515)],.013,ARMOR,u)
    tube([(x-.028,-.080,.53),(x,-.088 ,.53),(x+.028,-.080,.53)],.0018,RIM,u)
    for ss in (-1,1):
        limb((x+ss*.046,.005,.53),(x+ss*.066,.005,.53),[(0,.025,.025),(.4,.031,.032),(1,.026,.027)],ARMOR,u,24)
        torus_x(x+ss*.067,.005,.53,.020,.0025,METAL,u,arc=(0,2*pi))
        ell((x+ss*.070,.005,.53),(.003,.008,.008),RIM,u,12,6)
    profile([(.116,x,.004,.042,.047),(.16,x,.006,.047,.052),(.24,x,.014,.053,.057),(.33,x,.017,.063,.067),(.42,x,.011,.064,.06),(.512,x,0,.056,.047)],ARMOR,u,26)
    plate([(x-.038,-.045,.48),(x+.038,-.045,.48),(x+.033,-.061,.32),(x+.022,-.053,.19),(x,-.061,.157),(x-.022,-.053,.19),(x-.033,-.061,.32)],.011,METAL,u)
    tube([(x,-.057,.465),(x,-.068,.35),(x,-.061,.225),(x,-.065,.174)],.0026,SUIT,u)
    # boot foot via profile along Y
    limb((x,.066,.066),(x,-.181,.066),[(0,.051,.046),(.10,.057,.06),(.46,.058,.043),(.74,.06,.032),(.94,.055,.023),(1,.043,.017)],ARMOR,ft,24,axis=(1,0,0))
    # outsole extremely thin black solid
    limb((x,.061,.023),(x,-.183,.023),[(0,.052,.011),(.10,.058,.014),(.70,.062,.013),(.95,.057,.010),(1,.042,.005)],DARK,ft,20,axis=(1,0,0))
    tube([(x-s*.05,-.16,.042),(x,-.183,.039),(x+s*.05,-.16,.042)],.003,RIM,ft)
    tube([(x-.042,-.042,.087),(x,-.06,.102),(x+.042,-.042,.087)],.0035,METAL,ft)
    for j in range(4):
        y=-.03-j*.018;z=.102-j*.012
        tube([(x-.024,y,z),(x+.024,y-.008,z)],.0022,RIM,ft,6)
    for ss in (-1,1):
        torus_x(x+ss*.046,.008,.12,.016,.003,RIM,ft,n=20)
# arms and hands
for s,S in [(1,'left'),(-1,'right')]:
    ua,la,h=S+'UpperArm',S+'LowerArm',S+'Hand'
    ell((s*.194,0,1.345),(.064,.060,.064),ARMOR,ua,24,12)
    # shoulder accent cap and panels
    limb((s*.170,0,1.345),(s*.272,0,1.345),[(0,.05,.052),(.11,.06,.064),(.47,.062,.068),(.85,.053,.057),(1,.048,.05)],RED,ua,22)
    tube([(s*.21,-.059,1.378),(s*.237,-.053,1.399),(s*.265,-.043,1.392)],.0033,RIM,ua)
    limb((s*.24,0,1.345),(s*.449,0,1.345),[(0,.048,.056),(.10,.051,.061),(.48,.050,.054),(.8,.041,.045),(1,.034,.039)],RED,ua,22)
    limb((s*.285,0,1.345),(s*.406,0,1.345),[(0,.052,.056),(.08,.053,.057),(.86,.044,.045),(1,.039,.043)],RED,ua,22)
    tube([(s*.28,-.05,1.356),(s*.31,-.055,1.362),(s*.39,-.048,1.355)],.003,RIM,ua)
    ell((s*.444,0,1.345),(.04,.043,.043),SUIT,la,20,10)
    limb((s*.444,-.036,1.345),(s*.444,-.053,1.345),[(0,.026,.026),(.5,.032,.032),(1,.026,.026)],METAL,la,22,axis=(1,0,0))
    ell((s*.444,-.054,1.345),(.014,.003,.014),RED,la,18,8)
    limb((s*.447,0,1.345),(s*.665,0,1.345),[(0,.035,.037),(.12,.048,.047),(.24,.054,.05),(.72,.039,.041),(.96,.028,.032),(1,.028,.03)],ARMOR,la,22)
    # raised forearm facets and wrist metal rim
    plate([(s*.473,-.043,1.373),(s*.489,-.055,1.381),(s*.61,-.043,1.368),(s*.641,-.034,1.345),(s*.61,-.047,1.326),(s*.487,-.054,1.322)],.014,METAL,la)
    tube([(s*.49,-.056,1.373),(s*.58,-.05,1.363),(s*.631,-.038,1.348)],.0022,SUIT,la)
    ell((s*.503,-.060,1.344),(.013,.0028,.013),ARMOR,la,18,8)
    ell((s*.503,-.063,1.344),(.006,.002,.006),RIM,la,12,6)
    limb((s*.640,0,1.345),(s*.675,0,1.345),[(0,.031,.033),(.16,.033,.034),(.82,.033,.034),(1,.03,.031)],METAL,la,20)
    limb((s*.663,0,1.345),(s*.745,0,1.345),[(0,.03,.025),(.2,.041,.023),(.66,.044,.021),(.95,.039,.016),(1,.038,.014)],ARMOR,h,20,axis=(0,1,0))
    for f,y,l in [('Index',-.032,.078),('Middle',-.01,.088),('Ring',.013,.082),('Little',.032,.065)]:
        for i,seg in enumerate(['Proximal','Intermediate','Distal']):
            bn=S+f+seg; a,d,_,_=bones[bn]
            r=[.010,.008,.007][i] if f!='Little' else [.0085,.007,.006][i]
            limb(a,d,[(0,r,r*.82),(.18,r*1.03,r*.87),(.75,r*.91,r*.80),(1,r*.72,r*.7)],SUIT,bn,10)
            if i==0: ell(((a[0]+d[0])*.5,a[1],a[2]+.006),(abs(d[0]-a[0])*.37,r*.7,.004),RED,bn,12,6)
    for seg in ['Metacarpal','Proximal','Distal']:
        bn=S+'Thumb'+seg; a,d,_,_=bones[bn]
        limb(a,d,[(0,.011,.011),(.18,.011,.01),(.85,.009,.009),(1,.008,.008)],SUIT,bn,10)
# Sculpted facial surface: flatter cheeks / orbital region instead of a spherical mask.
fr=[(1.454,0,-.012,.025,.042),(1.466,0,-.008,.044,.061),(1.49,0,-.005,.060,.077),(1.507,0,-.005,.066,.083),(1.522,0,-.003,.071,.085),(1.55,0,-.001,.079,.087),(1.584,0,0,.084,.089),(1.618,0,.003,.084,.086),(1.652,0,.008,.079,.079),(1.683,0,.012,.066,.066),(1.703,0,.014,.042,.042),(1.716,0,.016,.002,.004)]
n=56
fv=[]
for z,cx,cy,rx,ry in fr:
    for i in range(n):
        a=2*pi*i/n;sn=sin(a)
        y=sn if sn>=0 else -(abs(sn)**.56)
        fv.append((cx+rx*cos(a),cy+ry*y,z))
ff=[]
for j in range(len(fr)-1):
    for i in range(n):ff.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
ff.extend([tuple(reversed(range(n))),tuple(range((len(fr)-1)*n,len(fr)*n))])
add(fv,ff,SKIN,'head')
# subtle nose: integrated bridge/tip with soft elliptical profile; lips layered.
profile([(1.529,0,-.079,.012,.009),(1.539,0,-.083,.018,.013),(1.548,0,-.085,.014,.019),(1.562,0,-.079,.008,.016),(1.584,0,-.076,.010,.009),(1.61,0,-.070,.013,.005)],SKIN,'head',20)
for s in (-1,1):
    ell((s*.012,-.088,1.541),(.010,.008,.007),SKIN,'head',16,8)
    # nostril shadow (tiny)
    ell((s*.009,-.095,1.536),(.0035,.0017,.0017),DARK,'head',12,6)
# Lip contours and dark mouth fill, morphs suitable for initial vowel animation.
mouth_top=[(-.025,-.085,1.508),(-.017,-.090,1.508),(-.008,-.092,1.510),(0,-.093,1.508),(.008,-.092,1.510),(.017,-.090,1.508),(.025,-.085,1.508)]
mouth_bot=[(-.025,-.085,1.507),(-.016,-.091,1.505),(0,-.094,1.504),(.016,-.091,1.505),(.025,-.085,1.507)]
mt=tube(mouth_top,.0025,LIP,'head',10);mb=tube(mouth_bot,.003,LIP,'head',10)
inner_top=[(x,y-.0007,z-.001) for x,y,z in mouth_top];inner_bot=[(x,y-.001,z+.001) for x,y,z in mouth_bot]
fill=add(inner_top+inner_bot,[tuple(range(len(inner_top)))+tuple(reversed(range(len(inner_top),len(inner_top)+len(inner_bot))))],DARK,'head',False)
for i in mt+mb:
    MORPH.setdefault('happy',[]).append((i,0,0,.004*(abs(V[i][0])/.025)**1.4))
for nm,xscale,open_top,open_bottom in [('aa',.87,.003,-.012),('ih',1.05,.001,-.003),('ou',.60,.004,-.006),('ee',1.08,.001,-.005),('oh',.73,.007,-.009)]:
    dst=MORPH.setdefault(nm,[])
    for ids,disp in [(mt,open_top),(mb,open_bottom),(fill[:len(inner_top)],open_top),(fill[len(inner_top):],open_bottom)]:
        for i in ids:
            x,y,z=V[i];fall=max(0,1-(abs(x)/.027)**2)
            dst.append((i,x*(xscale-1),-.0025*fall,disp*fall))

# Eyelids with almond profile, eyes following face curvature.
for s,S in [(1,'left'),(-1,'right')]:
    x=s*.037; z=1.597
    def ep(t,rad=1):
        xx=x+.021*cos(t)*rad
        zz=z+.0067*sin(t)*rad+(.002*(xx-x)*s/.023)
        yy=-.092+.017*(abs(xx)/.075)**2-.001*rad
        return (xx,yy,zz)
    ring=[ep(i*2*pi/32) for i in range(32)]
    lens_center=(x,-.092,z)
    ids=add([lens_center]+ring,[(0,1+i,1+(i+1)%32) for i in range(32)],EYE,'head')
    ir=ell((x,-.093,z),(.0075,.0027,.0074),IRIS,S+'Eye',24,10)
    pu=ell((x,-.096,z),(.004,.0015,.0042),DARK,S+'Eye',16,8)
    hi=ell((x-.003,-.0975,z+.0028),(.0015,.001,.0015),EYE,S+'Eye',12,6)
    lash=tube([ep(i*pi/16) for i in range(17)],.0017,DARK,'head',8,ratios=[.35]+[.65]+[1]*13+[.65,.3])
    for i in ids+ir+pu+hi+lash: MORPH.setdefault('blink'+S.capitalize(),[]).append((i,0,0,(z-V[i][2])*.95))
    # angular soft eyebrows; follow curvature
    tube([(s*.015,-.081,1.622),(s*.026,-.080,1.628),(s*.039,-.077,1.630),(s*.050,-.073,1.626),(s*.059,-.069,1.622)],.0031,HAIR,'head',9,ratios=[.4,.9,1,.72,.27])
    ell((s*.083,.008,1.568),(.017,.025,.034),SKIN,'head',20,10)
    # cyan seam on temples, accessory not weapon
    if s==1:
        tube([(s*.068,-.067,1.61),(s*.072,-.053,1.588),(s*.079,-.039,1.579)],.0023,CYAN,'head',6)
# Tiny forehead emissive identity indicator and black asymmetric decorative line.
ell((.030,-.074,1.654),(.0115,.0048,.012),METAL,'head',20,10)
ell((.030,-.079,1.654),(.008,.003,.0085),CYAN,'head',20,10)
tube([(.018,-.079,1.651),(.003,-.080,1.649),(-.018,-.080,1.633),(-.036,-.074,1.639)],.0016,DARK,'head',6)
# Hair cap: asymmetrical sloping hairline around face, full coverage at nape.
def hair_surface(t,u):
    # front t=0, side +/- pi/2, nape pi. u=0 hairline -> crown 1
    front=(cos(t)+1)/2
    start=-.63+1.19*front+.34*sin(t)*front
    a=start+(pi/2-start)*u
    rr=cos(a); return ( .091*rr*sin(t),.011-.096*rr*cos(t),1.621+.112*sin(a))
n=64; k=14
v=[hair_surface(2*pi*i/n,j/k) for j in range(k) for i in range(n)]+[(0,.011,1.733)]
f=[]
for j in range(k-1):
    for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
for i in range(n): f.append(((k-1)*n+i,(k-1)*n+(i+1)%n,len(v)-1))
add(v,f,HAIR,'head')
# Individual sculpted hair locks sweep crown toward one temple.
for i in range(25):
    t=-2.75+i*5.5/24
    pts=[]
    for j in range(13):
        u=j/13; p=Vector(hair_surface(t+.35*sin(pi*u),u)); p.x*=1.015; p.y=(p.y-.011)*1.015+.011; p.z+=.0010
        pts.append(p)
    tube(pts,.0008 if i%3 else .0015,HAIR2,'head',6,ratios=[.4]+[1]*11+[.16])
# Side-swept front fringe, pushed to the character's right side in reference.
for i in range(7):
    f=i/6
    pts=[(.016+.045*f,-.032,1.723),(-.020+.035*f,-.070,1.708),(-.057+.021*f,-.092,1.675),(-.072+.017*f,-.083,1.634),(-.080+.014*f,-.056,1.606),(-.074+.011*f,-.050,1.56)]
    tube(pts,.0065 if i%3 else .0088,HAIR if i%3 else HAIR2,'head',11,ratios=[.32,.75,1,.94,.4,.05])
for i in range(4):
    f=i/3
    pts=[(.041+.017*f,-.018,1.717),(.068+.008*f,-.057,1.675),(.080+.004*f,-.035,1.627),(.085+.003*f,-.008,1.594)]
    tube(pts,.006,HAIR if i!=2 else HAIR2,'head',10,ratios=[.44,1,.69,.07])
# Long high ponytail matching original back silhouette, curved near shoulder blades.
ell((0,.084,1.699),(.035,.040,.035),HAIR,'hairRoot',22,10)
torus_x(0,.083,1.694,.027,.0041,RED,'hairRoot')
path=[(0,.100,1.708),(.008,.141,1.714),(.010,.174,1.682),(.012,.186,1.626),(.015,.186,1.566),(.022,.166,1.506),(.006,.154,1.44),(-.012,.160,1.384),(.006,.153,1.32),(.016,.131,1.274),(.010,.118,1.239)]
rat=[.55,.81,1,1,.99,.94,.88,.74,.61,.37,.04]
tube(path,.046,HAIR,'hairTail',24,ratios=rat)
for i in range(18):
    th=2*pi*i/18; pts=[]
    for j,p in enumerate(path):
        k=rat[j];phi=th+.28*sin(j*.7+i*.6)
        pts.append((p[0]+.041*cos(phi)*k,p[1]+.031*sin(phi)*k,p[2]+.008*sin(phi)*k))
    tube(pts,.008 if i%3 else .010,HAIR2 if i%4==0 else HAIR,'hairTail',10,ratios=rat)
# Reference large rectangular silver ear housings with black central earcaps.
def headset_shell(s,x0,x1,ry,rz,mat,b='head'):
    n=32;rings=[]
    for t,k in [(0,.84),(.13,1),(.85,1),(1,.84)]:
        x=s*(x0+(x1-x0)*t); rings.append([(x,.009+math.copysign(abs(cos(th))**.5,cos(th))*ry*k,1.601+math.copysign(abs(sin(th))**.5,sin(th))*rz*k) for th in [2*pi*i/n for i in range(n)]])
    v=[p for r in rings for p in r];faces=[]
    for j in range(3):
        for i in range(n):faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    faces+=[tuple(reversed(range(n))),tuple(range(n*3,n*4))]
    add(v,faces,mat,b)
for s in (-1,1):
    headset_shell(s,.080,.111,.038,.046,ARMOR)
    headset_shell(s,.108,.126,.040,.047,METAL)
    limb((s*.124,.009,1.60),(s*.140,.009,1.6),[(0,.030,.030),(.23,.034,.034),(.8,.034,.034),(1,.029,.029)],ARMOR,'head',30)
    torus_x(s*.138,.009,1.60,.028,.0028,RIM,'head')
    limb((s*.137,.009,1.60),(s*.145,.009,1.6),[(0,.021,.021),(1,.018,.018)],DARK,'head',22)
    torus_x(s*.145,.009,1.6,.0135,.002,METAL,'head',n=24)
    ell((s*.147,.009,1.6),(.002,.006,.006),RIM,'head',12,8)
    for z in (1.632,1.577):
        ell((s*.117,-.031,z),(.006,.003,.006),RED,'head',14,8)
        ell((s*.117,-.033,z),(.0026,.0015,.0026),DARK,'head',12,6)
    tube([(s*.10,.014,1.643),(s*.096,.016,1.684),(s*.067,.011,1.721)],.008,ARMOR,'head',10)
    tube([(s*.104,.016,1.644),(s*.101,.018,1.686),(s*.071,.013,1.722)],.003,METAL,'head',8)
    # two tiny crest attachments purely visual tabs.
    limb((s*.078,.018,1.718),(s*.094,.028,1.748),[(0,.009,.009),(.1,.01,.01),(.85,.009,.008),(1,.006,.007)],ARMOR,'head',12)
    tube([(s*.076,.008,1.719),(s*.09,.02,1.742)],.0027,RIM,'head',6)
tube([(.079*cos(t),.015,1.674+.064*sin(t)) for t in [pi*i/28 for i in range(29)]],.0065,ARMOR,'head',10)
tube([(.080*cos(t),.019,1.678+.064*sin(t)) for t in [pi*i/28 for i in range(29)]],.0023,METAL,'head',8)
# Asymmetric red decorative wire trajectories matching headset-to-shoulder reference.
# Rigidly head-attached for avatar V0; no physical machinery implications.
for xrad,zrad,y0,phase,m,r in [(.169,.178,.105,0,RIM,.0025),(.187,.16,.158,.65,RED,.0029),(.153,.214,.19,-.45,RED,.002),(.174,.137,.085,.1,ARMOR,.0017)]:
    pts=[]
    for i in range(61):
        t=-.8+2*pi*i/60
        pts.append((xrad*cos(t+phase),y0+.056*sin(t*1.5+phase),1.59+zrad*sin(t)))
    tube(pts,r,m,'head',8)
for s in (-1,1):
    tube([(s*.132,.026,1.595),(s*.170,.066,1.57),(s*.201,.106,1.50),(s*.187,.108,1.438),(s*.142,.074,1.39)],.0028,RIM,'head',8)
    tube([(s*.128,.006,1.635),(s*.167,.045,1.652),(s*.181,.087,1.61),(s*.16,.13,1.53)],.0021,RED,'head',8)

# Create single skinned mesh. All original geometry. No textures or external dependency.
armdata=bpy.data.armatures.new('RedLotus humanoid rig')
rig=bpy.data.objects.new('RedLotus_Rig',armdata);bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig;rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
for name,(h,t,p,deform) in bones.items():
    b=armdata.edit_bones.new(name);b.head=h;b.tail=t;b.use_deform=deform
    if p:b.parent=armdata.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
rig.show_in_front=True
mesh=bpy.data.meshes.new('RedLotus original skinned mesh');mesh.from_pydata(V,[],F);mesh.update()
obj=bpy.data.objects.new('RedLotus_Avatar',mesh);bpy.context.collection.objects.link(obj)
for m in M:mesh.materials.append(m)
for poly,mi,sm in zip(mesh.polygons,FM,FS):poly.material_index=mi;poly.use_smooth=sm
import bmesh
bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free();mesh.update()
for bn in bones:obj.vertex_groups.new(name=bn)
bybone={}
for i,w in enumerate(W):
    d={w:1.0} if isinstance(w,str) else w
    for k,v in d.items():
        if v>0:bybone.setdefault(k,{}).setdefault(round(v,6),[]).append(i)
for bn,groups in bybone.items():
    for wt,ids in groups.items():obj.vertex_groups[bn].add(ids,wt,'REPLACE')
mod=obj.modifiers.new('Humanoid skin','ARMATURE'); mod.object=rig;obj.parent=rig
obj.shape_key_add(name='Basis',from_mix=False)
for name,entries in MORPH.items():
    key=obj.shape_key_add(name=name,from_mix=False)
    for i,x,y,z in entries: key.data[i].co+=Vector((x,y,z))
# Armature actions (rest geometry T-pose, poses live in clips).
scene=bpy.context.scene;scene.render.fps=24
def reset_pose():
    for p in rig.pose.bones:p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);p.location=(0,0,0)
def rot(name,axis,deg):
    b=rig.pose.bones[name];axis=b.bone.matrix_local.to_quaternion().inverted()@Vector(axis)
    b.rotation_quaternion=Quaternion(axis,math.radians(deg))
def compose(name,axes):
    b=rig.pose.bones[name]; inv=b.bone.matrix_local.to_quaternion().inverted()
    q=Quaternion()
    for axis,deg in axes:q=q@Quaternion(inv@Vector(axis),math.radians(deg))
    b.rotation_quaternion=q
def idle(phase=0):
    reset_pose()
    for s,S in [(1,'left'),(-1,'right')]:
        rot(S+'UpperArm',(0,1,0),s*(77+1.8*sin(phase)))
        rot(S+'LowerArm',(0,0,1),-s*(7+2*cos(phase)))
        rot(S+'Hand',(0,1,0),s*5)
        for f in ['Index','Middle','Ring','Little']:
            rot(S+f+'Proximal',(0,1,0),s*9)
            rot(S+f+'Intermediate',(0,1,0),s*8)
    rot('chest',(1,0,0),1.3*sin(phase));rot('head',(0,1,0),1.8*cos(phase))
    rot('hairTail',(1,0,0),2.0*sin(phase+.5))
def greet(phase):
    idle(0)
    # raise left arm out and hand up, elbow bends vertically into wave
    rot('leftUpperArm',(0,1,0),32)
    compose('leftLowerArm',[((0,1,0),-97),((1,0,0),-4)])
    compose('leftHand',[((1,0,0),15*sin(phase)),((0,1,0),8*sin(phase))])
    rot('head',(0,1,0),-5)
def listen(phase):
    idle(phase); rot('head',(1,0,0),-5+3*sin(phase));rot('neck',(0,1,0),-3)
def nod(phase):
    idle(0);rot('head',(1,0,0),8*sin(phase));rot('neck',(1,0,0),2*sin(phase))
def walk(phase):
    idle(phase)
    for s,S in [(1,'left'),(-1,'right')]:
        rot(S+'UpperLeg',(1,0,0),s*18*sin(phase));rot(S+'LowerLeg',(1,0,0),max(0,s*25*sin(phase)))
        compose(S+'UpperArm',[((0,1,0),s*77),((1,0,0),-s*10*sin(phase))])
    rig.pose.bones['hips'].location=(0,.006*abs(sin(phase)),0)
def make_action(name,n,func):
    rig.animation_data_create()
    action=bpy.data.actions.new(name);action.use_fake_user=True;rig.animation_data.action=action
    for fr in range(1,n+2,4):
        t=2*pi*(fr-1)/n;scene.frame_set(fr);func(t)
        for p in rig.pose.bones:
            p.keyframe_insert(data_path='rotation_quaternion',frame=fr,group=p.name)
        rig.pose.bones['hips'].keyframe_insert(data_path='location',frame=fr,group='hips')
    rig.animation_data.action=None;return action
actions=[make_action('Idle_Breathe',96,idle),make_action('Greeting_Wave',64,greet),make_action('Listening',96,listen),make_action('Acknowledge_Nod',40,nod),make_action('Walk_Cycle',48,walk)]
scene.frame_start=1;scene.frame_end=97;scene.frame_set(1);reset_pose()
# Rest file includes original materials, rig, mesh, morphs and all actions, plus studio environment added below.
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);obj.select_set(True);bpy.context.view_layer.objects.active=rig
# Export asset with embedded clips. glTF camera and stage are deliberately excluded.
bpy.ops.export_scene.gltf(filepath=str(OUT/'redlotus-avatar.glb'),export_format='GLB',use_selection=True,export_yup=True,export_animations=True,export_animation_mode='ACTIONS',export_skins=True,export_morph=True,export_force_sampling=True,export_all_influences=False,export_apply=False,export_materials='EXPORT')
# Add VRM 1.0 metadata to the GLB; preserve its binary payload. Standard PBR and humanoid mapping.
raw=(OUT/'redlotus-avatar.glb').read_bytes(); magic,version,total=struct.unpack_from('<4sII',raw,0)
assert magic==b'glTF' and version==2 and total==len(raw)
ln,tag=struct.unpack_from('<I4s',raw,12)
assert tag==b'JSON'; data=json.loads(raw[20:20+ln]); tail=raw[20+ln:]
node_names={node.get('name'):i for i,node in enumerate(data['nodes'])}
names=['hips','spine','chest','upperChest','neck','head']
for side in ('left','right'):
    names += [side+k for k in ['Eye','Shoulder','UpperArm','LowerArm','Hand','UpperLeg','LowerLeg','Foot','Toes','ThumbMetacarpal','ThumbProximal','ThumbDistal','IndexProximal','IndexIntermediate','IndexDistal','MiddleProximal','MiddleIntermediate','MiddleDistal','RingProximal','RingIntermediate','RingDistal','LittleProximal','LittleIntermediate','LittleDistal']]
assert all(x in node_names for x in names),set(names)-set(node_names)
morph_nodes=[]
for i,n in enumerate(data['nodes']):
    if 'mesh' not in n: continue
    target_names=data['meshes'][n['mesh']].get('extras',{}).get('targetNames',[])
    if target_names:morph_nodes.append((i,target_names))
def expression(name):
    return {'morphTargetBinds':[{'node':i,'index':t.index(name),'weight':1.0} for i,t in morph_nodes if name in t],'isBinary':False}
vrm={'specVersion':'1.0','meta':{'name':'Red Lotus • digital companion • concept 01','version':'0.1.0','authors':['YHHL / Red Lotus project'], 'copyrightInformation':'Original geometry generated for the YHHL project; preliminary visual concept.', 'licenseUrl':'https://vrm.dev/licenses/1.0/','avatarPermission':'everyone','allowExcessivelyViolentUsage':False,'allowExcessivelySexualUsage':False,'commercialUsage':'personalNonProfit','allowPoliticalOrReligiousUsage':False,'allowAntisocialOrHateUsage':False,'creditNotation':'required','allowRedistribution':False,'modification':'allowModification'},'humanoid':{'humanBones':{name:{'node':node_names[name]} for name in names}},'firstPerson':{'meshAnnotations':[{'node':i,'type':'auto'} for i,n in enumerate(data['nodes']) if 'mesh' in n]},'expressions':{'preset':{'happy':expression('happy'),'blinkLeft':expression('blinkLeft'),'blinkRight':expression('blinkRight'),'blink':{'morphTargetBinds':expression('blinkLeft')['morphTargetBinds']+expression('blinkRight')['morphTargetBinds'],'isBinary':False},**{k:expression(k) for k in ['aa','ih','ou','ee','oh']}}}}
data.setdefault('extensionsUsed',[]).append('VRMC_vrm');data.setdefault('extensions',{})['VRMC_vrm']=vrm
js=json.dumps(data,separators=(',',':'),ensure_ascii=False).encode('utf-8');js+=b' '*((-len(js))%4)
(OUT/'redlotus-avatar.vrm').write_bytes(struct.pack('<4sII',b'glTF',2,12+8+len(js)+len(tail))+struct.pack('<I4s',len(js),b'JSON')+js+tail)
# Studio preview, rendered with CPU Cycles. Separate scene objects excluded above.
def stage_mat(name,rgb,rough=.58):return material(name,rgb,0,rough)
FLOOR=stage_mat('studio floor',(.032,.037,.05))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,.006));floor=bpy.context.object;floor.name='Preview-only studio';floor.data.materials.append(FLOOR)
def light(name,loc,col,power,size,target=(0,0,1.0)):
    d=bpy.data.lights.new(name,'AREA');d.color=col;d.energy=power;d.shape='DISK';d.size=size
    o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
light('Key softbox',(-2.2,-3.4,3.1),(1,.86,.78),210,3)
light('Cool fill',(2.0,-2.4,1.8),(.50,.72,1),150,2.5)
light('Rim red',(1.4,1.8,2.4),(1,.20,.12),240,1.8)
light('Top rim',(-1.5,1.3,3.0),(.5,.8,1),160,1.8)
world=bpy.data.worlds.new('studio');world.use_nodes=True;world.node_tree.nodes.get('Background').inputs[0].default_value=(.025,.027,.041,1);world.node_tree.nodes.get('Background').inputs[1].default_value=.35;scene.world=world
camdata=bpy.data.cameras.new('Preview camera');cam=bpy.data.objects.new('Preview camera',camdata);bpy.context.collection.objects.link(cam);scene.camera=cam;camdata.type='ORTHO'
scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=False;scene.cycles.max_bounces=4
scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
def preview(name,loc,target,scale,w,h):
    cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camdata.ortho_scale=scale
    scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.filepath=str(OUT/name);bpy.ops.render.render(write_still=True)
rig.animation_data.action=actions[0];scene.frame_set(1);bpy.context.view_layer.update()
# Save editable source in studio/idle; use rest pose in GLB/VRM as exported. 
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'redlotus-avatar.blend'),compress=True)
preview('preview-full.jpg',(3.0,-7,2.10),(0,0,.88),2.10,840,1020)
preview('preview-portrait.jpg',(.21,-4.6,1.69),(0,0,1.51),.78,840,840)
preview('preview-front.jpg',(0,-6,.93),(0,0,.90),2.02,620,900)
preview('preview-side.jpg',(6,0,.93),(0,0,.90),2.02,620,900)
preview('preview-back.jpg',(0,6,.93),(0,0,.90),2.02,620,900)
rig.animation_data.action=actions[1];scene.frame_set(17);bpy.context.view_layer.update()
preview('preview-greeting.jpg',(3,-6,2.1),(0,0,.96),2.15,840,900)
# Documentation and basic metrics
tris=sum(len(p.vertices)-2 for p in mesh.polygons)
stats={'sourceVertices':len(mesh.vertices),'sourceFaces':len(mesh.polygons),'sourceTriangles':tris,'materialCount':len(M),'boneCount':len(bones),'shapeKeys':list(MORPH),'clips':[a.name for a in actions],'rig':'T pose, +Z glTF forward; Blender -Y forward','units':'meter','textureCount':0,'vrmHumanBoneCount':len(names),'vrmExpressionBindings':{k:len(v['morphTargetBinds']) for k,v in vrm['expressions']['preset'].items()}}
(OUT/'asset-stats.json').write_text(json.dumps(stats,indent=2)+'\n')
print('AVATAR_STATS',json.dumps(stats))
