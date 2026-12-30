"""shot(name,u,i) -> arguments for scene.state; u runs 0..1 inside the shot, i = small pose variation"""
import math
CX,KX,BX=60.,-60.,120.
CO=(.50,-2.62,-.07)          # captain's feet-origin outside is set so that his hips are at the window
def capo(x=0,y=0,z=0): return (.50+x,-2.55+y,.06+z)
CI=(CX+.50,-1.10,.42)
def shot(n,u=0.,i=0):
    i=int(i)%3; r=lambda v:round(v,3); w=f'capO{i}'; ho={w:(.47,-2.62,-.17)}; c=f'capI{i}'; hi={c:CI}
    if n=='hook': return dict(parts=['plane'],cam_=((2.0,-4.9,1.55),(.45,-2.1,.95),46),who=[w],pos=ho,sky=r(.05*i),roll=(0,2,-2)[i],sunz=20)
    if n=='hook2': return dict(parts=['plane'],cam_=((3.6,-6.2,.9),(.3,-1.2,.55),50),who=[w],pos=ho,sky=r(.05*i),roll=6,sunz=20)
    if n=='face': return dict(parts=['plane'],cam_=((1.45,-3.0,1.95),(.50,-2.22,1.22),34),who=[w],pos=ho,sky=r(.05*i),sunz=20)
    if n=='wide': return dict(parts=['plane','glassx'],cam_=((9,-22,4.5),(.6,2,.6),40),plane=(0,r(3-4*u),0),sky=r(.12*u),sunz=20)
    if n=='dive': return dict(parts=['plane'],cam_=((12,-18,-1.0),(0,2,.6),42),plane=(0,r(3-3*u),r(3.4-5.5*u),r(.34+.06*u),-.25),who=['capO0'],pos=dict(capO0=(.47,-2.62,-.17)),sky=r(.2*u),roll=8,sunz=20)
    if n=='dive2': return dict(parts=['plane'],cam_=((-9,-15,7),(.3,2,.3),40),plane=(0,r(3-4*u),r(1-1.6*u),.10,.12),who=['capO0'],pos=dict(capO0=(.47,-2.62,-.17)),sky=r(.5+.2*u),roll=-5,sunz=-10)
    if n=='pop': return dict(parts=['plane','pane'],cam_=((2.7,-6.0,1.2),(.45,-2.6,.75),44),pane=(r(.5+.9*u),r(-3.0-1.4*u+1.2*u*u),r(1.0+1.5*u),r(5*u-.9),r(3*u),r(4*u)),sky=.02,sunz=20)
    if n=='wing': return dict(parts=['plane'],cam_=((1.35,-5.2,2.75),(1.75,6,-.6),52),who=[w],pos=ho,sky=r(.05*i),sunz=20)
    if n=='cabin': return dict(parts=['cabin'],cam_=((KX-.25,-1.55,1.42),(KX+.80,.3,1.0),50),who=['pa0','pa1','pa2'],fill=((KX,-1.4,1.9),(KX+.8,.2,1),22))
    if n=='cabinx': return dict(parts=['cabin'],cam_=((KX-.15,-1.45,1.35),(KX+.82,.3,1.02),48),who=['pb0','pb1','pb2'],fill=((KX,-1.4,1.9),(KX+.8,.2,1),22),roll=(-7,5,-3)[i])
    if n=='calm': return dict(parts=['ck','ckL','ckR','glass0'],cam_=((CX-.62,1.35,1.68),(CX+.36,-.5,1.16),50),who=['capSit','copSit'],fill=((CX-.2,1.2,1.95),(CX+.4,-.1,1.2),14),fill2=18)
    if n=='legs': return dict(parts=['ck','ckL','ckB','papers'],cam_=((CX-.98,-.35,1.55),(CX+.40,-.84,1.30),64),who=[c,'stRun'],pos={**hi,'stRun':(CX+.10,r(.75-.8*u),0,.35)},fill=((CX-.9,-.5,1.95),(CX+.3,-.7,1.2),18),fill2=10,alarm=6*(i%2),pap=i)
    if n=='blast': return dict(parts=['ck','ckL','ckR','ckB','papers'],cam_=((CX+.05,1.15,1.62),(CX+.33,-1.,1.38),52),who=[c,'cop1'],pos=hi,fill2=16,alarm=8*(i%2),pap=i,roll=(-5,3,0)[i])
    G={f'stA{i}':(CX+.18,-.44,0,.62)}
    if n=='grab': return dict(parts=['ck','ckL','ckB','papers'],cam_=((CX-.92,-.55,1.58),(CX+.40,-.84,1.36),60),who=[c,f'stA{i}'],pos={**hi,**G},fill=((CX-.8,-.7,1.95),(CX+.3,-.7,1.4),16),fill2=10,alarm=6*(i%2),pap=i)
    if n=='sface': return dict(parts=['ck','ckL','ckB'],cam_=((CX-.42,-.92,1.60),(CX+.33,-.52,1.55),40),who=[c,f'stF{i}'],pos={**hi,f'stF{i}':(CX+.20,-.36,0,.5)},fill=((CX-.5,-1.0,1.9),(CX+.3,-.5,1.5),7),fill2=10,alarm=6*(i%2))
    if n=='cop': return dict(parts=['ck','ckL','ckR','ckB'],cam_=((CX-.36,-1.0,1.36),(CX-.50,.0,1.19),46),who=[f'cop{i}',c],pos=hi,fill=((CX-.2,-1.1,1.75),(CX-.5,0,1.2),10),fill2=10,alarm=3,pap=i)
    if n=='copy': return dict(parts=['ck','ckL','ckR','ckB'],cam_=((CX+.12,-.82,1.36),(CX-.50,.0,1.20),46),who=['cop1' if i%2 else 'cop2'],fill=((CX+.1,-1.0,1.75),(CX-.5,0,1.2),10),fill2=10,alarm=3*(i%2))
    if n=='three': return dict(parts=['ck','ckL','papers'],cam_=((CX-.85,.80,1.85),(CX+.36,-.62,1.22),54),who=[c,'stA1',f'stB{i%2}'],pos={**hi,'stA1':(CX+.10,-.52,0,.72),f'stB{i%2}':(CX+.66,-.36,0,-.12)},fill=((CX-.9,.3,1.95),(CX+.3,-.5,1.3),22),fill2=12,alarm=6*(i%2),pap=i)
    if n=='land': z=r(2.95+.9*max(0,1-u*1.6)); return dict(parts=['plane','gear','runway'],cam_=((12,r(-26+0*u),1.6),(1.5,r(4-9*u),2.6),40),plane=(0,r(6-15*u),z,r(-.05*max(0,1-u*1.3))),sky=.6,sunz=20)
    if n=='bolts': return dict(parts=['bolts'],cam_=((BX+.02,-2.0,.72),(BX,0,.25),31),fill=((BX-1.,-1.0,1.4),(BX,0,.2),22),sunz=60,f=5)
    if n=='end': return dict(parts=['ck','ckL','ckR','ckB','glass0'],cam_=((CX+.10,-.98,1.42),(CX+.50,.02,1.20),44),who=['capEnd'],fill=((CX+.05,-1.15,1.8),(CX+.5,0,1.2),14),fill2=10)
    if n=='boltz': return dict(parts=['bolts'],cam_=((BX+.52,-1.05,.62),(BX+.13,0,.27),30),fill=((BX-1.,-1.0,1.4),(BX,0,.2),22),sunz=60,f=4)
