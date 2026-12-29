"""Every shot of the story: shot(name,u) -> arguments for scene.state. u runs 0..1 inside the shot."""
import math
SX,YX=60.,-60.; r=lambda v:round(v,3); CY=-3.2
def shot(n,u=0.,m='c',i=0):
    i=int(i)%4
    if n=='run':  y=r(-1.9-4.6*u); return dict(parts=['church'],cam_=((.25,y-3.1,1.2),(.05,y,1.36),50),who=[f'bR{i}',f'mR{i}','gStop'],pos={f'bR{i}':(-.36,y,0),f'mR{i}':(.40,y+.12,0),'gStop':(.02,-.75,.45)},fill=((-.5,y-3,2.2),(0,y,1.3),60))
    if n=='gface': return dict(parts=['church'],cam_=((.22,-2.0,2.12),(.02,-.75,2.07),33),who=['gFace'],pos={'gFace':(.02,-.75,.45)},fill=((-.8,-2.2,2.6),(0,-.75,2.1),25))
    if n=='van':  y=r(-1-13*u**1.4); return dict(parts=['street','van','vsign'],cam_=((SX+.75,5.2,1.25),(SX-.05,y+1,1.35),40),van=(SX,y,0))
    if n=='bike': y=r(-14*u); return dict(parts=['street','bike'],cam_=((SX-.42,y-2.05,.72),(SX+.02,y-.05,.98),44),who=[f'gB{i}'],bike=(SX,y,0),crank=i*math.pi/2,fill=((SX-1,y-2.2,1.6),(SX,y,1.1),25))
    if n=='chase': y=r(-20-9*u); v=r(y-9.2+1.2*u); return dict(parts=['street','bike','van','vsign'],cam_=((SX+1.9,y+3.2,1.85),(SX+.1,y-3.2,.85),46),who=[f'gB{i}'],bike=(SX+.75,y,0),crank=i*math.pi/2,van=(SX-.3,v,0))
    if n=='park': return dict(parts=['yard','van','vsign'],cam_=((YX+4.4,-7.6,1.55),(YX+.6,-1.5,1.35),48),who=['gHide'],van=(YX-.8,-9.6+0,0) if 0 else (YX-1.3,r(-3.2-1.6*(1-u)),0))
    if n=='hide': return dict(parts=['yard'],cam_=((YX+2.35,-4.35,1.98),(YX+2.74,-2.4,1.40),32),who=['gHide'],red=int(m),fill=((YX+1.6,-4.6,2.2),(YX+2.75,-2.4,1.4),30))
    if n=='alarm': return dict(parts=['yard'],cam_=((YX+.5,-1.75,2.05),(YX,0,2.72),36),red=int(m))
    if n=='burst': y=r(.9-4.3*u); return dict(parts=['yard','cart',f'lump{i%3}'],cam_=((YX+.95,-6.0,2.05),(YX-.02,-.8,1.08),40),who=[f'bP{i}',f'mP{i}'],cart=(YX,y,.02),door=1,red=i%2,fill=((YX-1,-5,2.4),(YX,y,1.2),70))
    if n=='lump': return dict(parts=['yard','cart',f'lump{i}'],cam_=((YX+.55,CY-1.95,1.95),(YX+.0,CY+.25,1.20),42),who=['bSc','mS'],cart=(YX,CY,0),door=1)
    if n=='bride': return dict(parts=['yard','cart','lump0'],cam_=((YX-.10,CY-.40,1.70),(YX-.36,CY+1.3,1.50),33),who=['bS'+m,'mS'],cart=(YX,CY,0),door=1,fill=((YX-.6,CY-.6,2.),(YX-.3,CY+1.2,1.5),12))
    if n=='guard': y=r(.6-1.9*u); return dict(parts=['yard'],cam_=((YX-.55,-4.3,1.2),(YX-.02,-.4,1.35),36),who=[f'guR{i}'],pos={f'guR{i}':(YX,y,.02)},door=1,red=i%2,fill=((YX-1,-4,2.2),(YX,y,1.4),50))
    G=((YX-.45,CY-2.75,1.75),(YX+.22,CY+.25,1.32),42); bk=['bSc','mS']; fl=((YX-1.,CY-2.,2.2),(YX+.3,CY,1.4),35)
    if n=='grab': return dict(parts=['yard','cart','lump0'],cam_=G,who=bk+['gG'],cart=(YX,CY,0),door=1,fill=fl)
    if n=='pull': return dict(parts=['yard','cart','heap',f'pull{i}'],cam_=G,who=bk+['gU','oTc'],cart=(YX,CY,0),door=1,fill=fl)
    if n=='reveal': return dict(parts=['yard','cart','heap'],cam_=((YX-.35,CY-2.05,1.60),(YX+.27,CY+.15,1.40),46),who=['bJ','mJ','gXc','oFc'],cart=(YX,CY,0),door=1,fill=fl)
    if n=='gx':  return dict(parts=['yard','cart','heap'],cam_=((YX-.35,CY-.75,1.62),(YX+.93,CY+.03,1.60),35),who=['gX'+m],cart=(YX,CY,0),door=1,fill=((YX-.4,CY-.9,2.1),(YX+.9,CY,1.6),14))
    if n=='oma': return dict(parts=['yard','cart','heap'],cam_=((YX-.10,CY-1.0,1.50),(YX+.02,CY+.1,1.40),36),who=['oF'+m,'bJ','mJ'],cart=(YX,CY,0),door=1,fill=((YX-.25,CY-1.4,1.35),(YX,CY,1.45),42))
    if n=='omat': return dict(parts=['yard','cart','heap'],cam_=((YX+.95,CY-1.9,1.50),(YX-.42,CY+.6,1.52),44),who=['oT'+m,'bJ'],cart=(YX,CY,0),door=.0,fill=((YX+.3,CY-2,2.2),(YX,CY,1.4),50))
    if n=='aisle': y=r(-3.6-1.7*u); return dict(parts=['church','cart','heap'],cam_=((.18,y-3.2,1.30),(.0,y+.1,1.42),48),who=['oU'+m,'gW0','bW0','mJ'],cart=(0,y,0),pt=(r(.12+1.1*u),(-.36,y,1.85)),fill=((-.8,y-2.6,2.2),(0,y,1.3),80))
