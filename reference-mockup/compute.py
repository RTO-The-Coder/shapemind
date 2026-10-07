import json, math
from sympy import Point, Triangle, sqrt, cos, sin, pi, N, rad, asin, deg, tan, Polygon as SP, nsimplify
from shapely.geometry import Polygon, box
import numpy as np
out={}
# 1 Triangle a=5,b=7,C=60
C=Point(0,0); A=Point(7,0); B=Point(5*cos(pi/3),5*sin(pi/3))
T=Triangle(A,B,C)
c=A.distance(B); cc=T.circumcircle
angs={str(k):float(deg(v)) for k,v in T.angles.items()}
out['t1']=dict(A=[float(A.x),float(A.y)],B=[float(B.x),float(B.y)],C=[0,0],c_exact=str(c),c=float(c),
  area_exact=str(T.area),area=float(T.area),R_exact=str(cc.radius),R=float(cc.radius),
  center=[float(cc.center.x),float(cc.center.y)],
  angA=float(deg(T.angles[A])),angB=float(deg(T.angles[B])),angC=float(deg(T.angles[C])))
# 2 trig
x=np.linspace(0,2*np.pi,9); out['t2']=dict(n=200)
# 3 tree: shadow 12, angle 35
h=12*math.tan(math.radians(35)); out['t3']=dict(h=h, hyp=math.hypot(12,h))
# 4 overlap
r=box(0,0,8,5); t=Polygon([(4,2),(12,2),(6,9)]); I=r.intersection(t)
out['t4']=dict(rect=r.area,tri=t.area,inter=I.area,coords=list(I.exterior.coords),union=r.union(t).area)
# 5 SSA a=7,b=10,A=40
a,b,Ad=7,10,40
sB=b*math.sin(math.radians(Ad))/a
B1=math.degrees(math.asin(sB)); B2=180-B1
sols=[]
for Bd in (B1,B2):
  Cd=180-Ad-Bd; c=a*math.sin(math.radians(Cd))/math.sin(math.radians(Ad))
  sols.append(dict(B=Bd,C=Cd,c=c,area=0.5*b*c*math.sin(math.radians(Ad))))
out['t5']=dict(sinB=sB,sols=sols)
print(json.dumps(out,indent=1))
json.dump(out,open('vals.json','w'))
