import cairocffi as C, numpy as np, math, cv2
W,H=2112,1188
def h(c): return tuple(int(c[i:i+2],16)/255 for i in(1,3,5))
SKY1,SKY2='#070b18','#1c2a48'; SNOW='#8ea3c4'; WARM='#ffc56b'; INK='#04060d'
class P:
    def __init__(s):
        s.sf=C.ImageSurface(C.FORMAT_RGB24,W,H); s.c=C.Context(s.sf); s.g=C.ImageSurface(C.FORMAT_RGB24,W,H); s.gc=C.Context(s.g)
    def grad(s,x0,y0,x1,y1,w,hh,a,b,horiz=False):
        g=C.LinearGradient(x0,y0,x1 if horiz else x0,y0 if horiz else y1); g.add_color_stop_rgb(0,*h(a)); g.add_color_stop_rgb(1,*h(b))
        s.c.set_source(g); s.c.rectangle(x0,y0,w,hh); s.c.fill()
    def r(s,x,y,w,hh,col,rad=0,glow=0):
        for c,k in((s.c,1),(s.gc,glow)):
            if not k: continue
            c.set_source_rgb(*[v*k for v in h(col)]); c.new_path()
            if rad:
                for cx,cy,a in((x+w-rad,y+rad,-90),(x+w-rad,y+hh-rad,0),(x+rad,y+hh-rad,90),(x+rad,y+rad,180)): c.arc(cx,cy,rad,math.radians(a),math.radians(a+90))
                c.close_path()
            else: c.rectangle(x,y,w,hh)
            c.fill()
    def poly(s,p,col):
        s.c.set_source_rgb(*h(col)); s.c.new_path(); [s.c.line_to(*q) for q in p]; s.c.close_path(); s.c.fill()
    def el(s,x,y,a,b,col,glow=0):
        for c,k in((s.c,1),(s.gc,glow)):
            if not k: continue
            c.save(); c.translate(x,y); c.scale(a,b); c.new_path(); c.arc(0,0,1,0,7); c.restore(); c.set_source_rgb(*[v*k for v in h(col)]); c.fill()
    def line(s,p,col,w):
        s.c.set_source_rgb(*h(col)); s.c.set_line_width(w); s.c.set_line_cap(1); s.c.set_line_join(1); s.c.new_path(); [s.c.line_to(*q) for q in p]; s.c.stroke()
    def tx(s,t,x,y,sz,col,font='Special Elite',ang=0,center=True,slant=0):
        c=s.c; c.save(); c.select_font_face(font,slant,0); c.set_font_size(sz); e=c.text_extents(t); c.translate(x,y); c.rotate(ang); c.move_to(-e[2]/2 if center else 0,0); c.set_source_rgb(*h(col)); c.show_text(t); c.restore()
    def shade(s,x,y,r0,r1,a):   # donker naar de randen
        g=C.RadialGradient(x,y,r0,x,y,r1); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,.02,a); s.c.set_source(g); s.c.paint()
    def pool(s,x,y,r,col,a):    # lichtplas
        g=C.RadialGradient(x,y,0,x,y,r); q=h(col); g.add_color_stop_rgba(0,*q,a); g.add_color_stop_rgba(1,*q,0); s.c.set_source(g); s.c.paint()
    def out(s):
        f=lambda S:np.frombuffer(S.get_data(),np.uint8).reshape(H,S.get_stride()//4,4)[:,:W,2::-1].copy()
        s.sf.flush(); s.g.flush(); b=f(s.sf); g=cv2.resize(f(s.g),(W//4,H//4),interpolation=cv2.INTER_AREA)
        g=cv2.addWeighted(cv2.GaussianBlur(g,(0,0),9),.8,cv2.GaussianBlur(g,(0,0),38),1.3,0)
        return b,cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
def sky(p,hz,a=SKY1,b=SKY2,gr=('#7f94b6','#3a4b6c')):
    p.grad(0,0,W,hz,W,hz,a,b); p.grad(0,hz,W,H,W,H-hz,*gr)
def house(p,x,base,w,hh,body,lit=(),num=None,roof='#0a0f1c',dark='#121a2c',warm=WARM,glow=.55):
    t=base-hh; k=w/200
    p.r(x+w*.68,t-w*.62,w*.12,w*.45,'#3a3340'); p.poly([(x-8*k,t),(x+w/2,t-w*.62),(x+w+8*k,t)],roof)
    p.line([(x-10*k,t),(x+w/2,t-w*.64),(x+w+10*k,t)],SNOW,9*k); p.r(x+w*.665,t-w*.655,w*.15,9*k,SNOW)
    p.poly([(x,base),(x,t),(x+w/2,t-w*.56),(x+w,t),(x+w,base)],body)
    ws=[(.14,.10),(.60,.10),(.14,.50)]
    for i,(a,b) in enumerate(ws):
        on=i in lit; X,Y,ww,wh=x+a*w,t+b*hh,.27*w,.25*hh
        p.r(X-4*k,Y-4*k,ww+8*k,wh+8*k,roof); p.r(X,Y,ww,wh,warm if on else dark,0,glow if on else 0)
        p.r(X+ww/2-2*k,Y,4*k,wh,roof); p.r(X,Y+wh/2-2*k,ww,4*k,roof); p.r(X-6*k,Y+wh+3*k,ww+12*k,7*k,SNOW)
    p.r(x+.60*w,base-.46*hh,.26*w,.46*hh,roof); p.r(x+.62*w,base-.44*hh,.22*w,.44*hh,'#1b1620'); p.el(x+.81*w,base-.2*hh,3*k,3*k,'#b08a4a')
    if num: p.tx(num,x+.73*w,base-.49*hh,.10*w,'#c9d3e6','Fira Sans')
def lamp(p,x,b,k=1):
    p.r(x-4*k,b-300*k,8*k,300*k,INK); p.line([(x,b-300*k),(x+50*k,b-318*k)],INK,7*k); p.poly([(x+32*k,b-316*k),(x+68*k,b-316*k),(x+78*k,b-292*k),(x+22*k,b-292*k)],INK)
    p.r(x+28*k,b-292*k,44*k,9*k,'#ffe2ae',0,1); p.pool(x+50*k,b+10*k,190*k,WARM,.3)
def tree(p,x,b,k,col=INK,seed=1):
    rg=np.random.default_rng(seed)
    def br(x,y,a,l,w):
        if w<1.2: return
        X,Y=x+l*math.cos(a),y+l*math.sin(a); p.line([(x,y),(X,Y)],col,w)
        for d in(-.45,.4): br(X,Y,a+d+rg.uniform(-.2,.2),l*rg.uniform(.66,.82),w*.64)
    br(x,b,-math.pi/2,120*k,20*k)
def fence(p,x0,x1,b,col):
    for x in range(x0,x1,120): p.r(x,b-70,12,74,col); p.r(x-3,b-76,18,8,SNOW)
    for y in(52,26): p.r(x0,b-y,x1-x0,5,col)
def van(p,x,b,k,front=False):
    p.r(x,b-130*k,260*k,115*k,'#4a5d85',10*k); p.poly([(x+255*k,b-125*k),(x+300*k,b-120*k),(x+340*k,b-70*k),(x+350*k,b-15*k),(x+255*k,b-15*k)],'#4a5d85'); p.poly([(x+270*k,b-112*k),(x+297*k,b-110*k),(x+325*k,b-72*k),(x+270*k,b-72*k)],'#0b1220')
    for q in(60,290): p.el(x+q*k,b-14*k,24*k,24*k,INK); p.el(x+q*k,b-14*k,10*k,10*k,'#55617a')
    p.r(x-2*k,b-136*k,262*k,8*k,SNOW); p.r(x+340*k,b-52*k,10*k,16*k,'#fff0c8',0,1)
BOD=['#26304a','#2f2a40','#22364a','#33303c']
def street(lights=True):
    p=P(); sky(p,780); tree(p,1890,800,1.1,'#0c1222',4)
    for i in range(12): house(p,60+i*137,800,122,150+(i*37%4)*11,BOD[i%4],[(0,),(1,2),(),(2,),(0,1),(2,),(),(1,),(0,2),(2,),(1,),()][i])
    p.grad(0,798,W,900,W,110,'#8ea3c4','#66799b'); p.grad(0,890,W,H,W,H-890,'#2a364f','#1a2336')
    for x in(230,800,1370): lamp(p,x,890,.95)
    van(p,250,985,.95); p.shade(950,700,600,1500,.75); return p.out()
def box(p,x,y,k,label=None,open_=False):
    w,hh,d=560*k,330*k,130*k
    p.el(x+w/2,y+hh,w*.62,40*k,'#0a0a10')
    p.r(x,y,w,hh,'#9a6b3f'); 
    if open_:
        p.poly([(x,y),(x+70*k,y-d),(x+w-70*k,y-d),(x+w,y)],'#24160c'); p.poly([(x,y),(x+70*k,y-d),(x-90*k,y-d*.6),(x-140*k,y+30*k)],'#b9875a'); p.poly([(x+w,y),(x+w-70*k,y-d),(x+w+90*k,y-d*.6),(x+w+140*k,y+30*k)],'#8a5d35')
    else:
        p.poly([(x,y),(x+70*k,y-d),(x+w-70*k,y-d),(x+w,y)],'#b9875a'); p.poly([(x+w*.44,y),(x+w*.455,y-d),(x+w*.545,y-d),(x+w*.56,y)],'#d3b083')
        p.r(x+w*.44,y,w*.12,hh*.3,'#c39d6e')
    if label: p.r(x+w*.1,y+hh*.38,w*.8,hh*.5,'#e9e2d0',6*k); p.tx(label,x+w/2,y+hh*.7,46*k,'#1c1a1a')
def parcel():
    p=P(); p.grad(0,0,W,H,W,H,'#0a0d17','#141a28')
    for x in range(0,W,300): p.r(x,0,6,640,'#1b2335')
    p.r(0,300,W,14,'#1f2840'); p.r(0,640,W,H-640,'#171c29'); p.pool(1056,560,760,WARM,.3)
    box(p,720,470,1.2); p.shade(1056,600,420,1200,.85); return p.out()
def label():
    p=P(); p.grad(0,0,W,H,W,H,'#a87748','#7d532e'); p.r(1500,0,240,H,'#c39d6e')
    rg=np.random.default_rng(3)
    for i in range(260): x,y=rg.uniform(0,W),rg.uniform(0,H); p.line([(x,y),(x+rg.uniform(20,90),y)],'#8a5d35',1.5)
    p.r(440,250,1230,560,'#3f2a17',10); p.r(424,232,1230,560,'#e9e2d0',10)
    p.tx('DELIVER TO',510,330,44,'#8b8374',center=False); p.r(510,430,700,5,'#b9b09d')
    p.tx('13 Linden Street',1040,590,132,'#1c1a1a')
    x=510
    while x<1500: w=int(rg.integers(3,13)); p.r(x,660,w,84,'#1c1a1a'); x+=w+int(rg.integers(4,14))
    p.shade(1056,520,480,1250,.88); return p.out()
def field(h13=0,day=False):
    p=P()
    if day: sky(p,790,'#5d6b80','#aab4c0',('#d5dce5','#9aa6b6')); q=dict(body='#4a5468',roof='#2c3444',dark='#39445a')
    else: sky(p,790); q=dict(body='#26304a')
    tree(p,1960,800,.9,'#4a5468' if day else '#0c1222',9)
    if not day or 1: fence(p,1010,W,815,'#4c566a' if day else '#121a2c')
    if h13: p.r(1180,715,420,110,'#7f94b6' if not day else '#fff'); house(p,1240,870,330,360,'#1a1822',(0,),'13',glow=.8); p.pool(1330,900,330,WARM,.22)
    for i,n in enumerate(('10','11','12')): house(p,40+i*300,860,262,300,q['body'],() if day else((1,),(2,),(0,2))[i],n,q.get('roof','#0a0f1c'),q.get('dark','#121a2c'))
    if not day: lamp(p,930,940,1.25); p.shade(1100,700,560,1450,.75)
    else: p.shade(1056,650,700,1500,.45)
    return p.out()
def houseplate():
    p=P(); sky(p,800); tree(p,330,830,1.5,'#0a0f1c',2); tree(p,1820,830,1.35,'#0a0f1c',6)
    house(p,800,890,520,520,'#1a1822',(0,),'13',glow=.8); p.pool(940,950,420,WARM,.25)
    p.poly([(1120,890),(1240,890),(1420,H),(960,H)],'#a5b7d2'); p.shade(1000,640,480,1300,.8); return p.out()
def door(slot=False):
    p=P(); p.grad(0,0,W,H,W,H,'#1c1a24','#121019')
    for y in range(0,H,58):
        for x in range(-60*((y//58)%2),W,124): p.r(x,y,118,52,'#231f2b')
    p.r(660,40,800,H,'#0a0910'); p.r(700,80,720,H,'#33202a')
    for x in(760,1090): p.r(x,140,270,380,'#291821'); p.r(x+12,152,246,356,'#2e1c26')
    p.r(760,790,600,330,'#291821'); p.tx('13',1060,480+0,110,'#c59a52','Playfair Display'); 
    p.r(860,600,400,120,'#8d6b36',14); p.r(884,622,352,76,'#07060a',6)
    if slot:
        p.r(884,612,352,18,'#b98f4e',6); [p.el(x,662,17,12,'#c9ccd2',.25) or p.el(x+2,662,8,10,'#050507') for x in(1010,1110)]
    else: p.r(880,618,360,84,'#a67f42',8); p.r(900,690,320,5,'#6d5127')
    p.el(1375,650,17,17,'#c59a52'); p.r(1530,560,90,150,'#6d5127',14); p.el(1575,635,26,26,'#e8dcc0',.35)
    p.r(620,1100,880,100,'#7f94b6'); p.shade(1060,640,380 if slot else 480,1050 if slot else 1200,.9); return p.out()
def woman():
    p=P(); p.grad(0,0,W,H,W,H,'#8a94a3','#6a7484')
    for y in range(0,H,58):
        for x in range(-60*((y//58)%2),W,124): p.r(x,y,118,52,'#7a8494')
    p.r(760,60,620,H,'#2c3444'); p.r(800,100,540,H,'#d99b4e'); p.grad(800,100,1340,H,540,H-100,'#e0a95f','#8a5a2c')
    p.r(1250,100,90,H,'#5a3b28'); p.tx('12',1500,360,110,'#e8edf4','Playfair Display')
    d='#241d28'; p.poly([(930,H),(945,650),(985,520),(1115,520),(1160,650),(1190,H)],d); p.r(1022,450,60,90,d); p.el(1052,400,70,84,d); p.el(1080,330,44,38,d)
    p.line([(985,560),(925,740),(1010,800)],d,46); p.line([(1115,560),(1180,740),(1090,800)],d,46)
    p.r(0,1090,W,100,'#cfd6df'); p.shade(1060,560,480,1300,.7); return p.out()
def kitch(p):
    p.grad(0,0,W,H,W,H,'#0b101d','#141a2a'); p.r(1330,130,480,440,'#070a12'); p.grad(1350,150,1790,550,440,400,'#1c2a48','#3a4b6c'); p.r(1564,150,12,400,'#070a12'); p.r(1350,345,440,12,'#070a12')
    p.pool(1250,860,700,'#5f7bb0',.35); p.r(0,800,W,H,'#241a18'); p.r(0,800,W,10,'#4a3830')
def clock(p):
    p.el(420,300,120,120,'#cfd6df'); p.el(420,300,108,108,'#e9ecef'); p.line([(420,300),(485,300)],'#1c1a1a',12); p.line([(420,300),(420,215)],'#1c1a1a',8)
def kitchen():
    p=P(); kitch(p); clock(p); box(p,820,600,.85,'13 Linden Street'); p.shade(1060,620,520,1250,.8); return p.out()
def dbell(p,x,y,k):
    p.line([(x-90*k,y+70*k),(x-190*k,y+30*k),(x-160*k,y-40*k)],'#a5432f',7*k); p.line([(x+90*k,y+70*k),(x+180*k,y+40*k),(x+210*k,y-30*k)],'#3f5f8f',7*k)
    p.el(x,y+8*k,132*k,132*k,'#3a2810'); p.el(x,y,130*k,130*k,'#a67f42'); p.el(x,y,108*k,108*k,'#c59a52'); p.el(x,y,62*k,62*k,'#7a5a2a'); p.el(x,y,50*k,50*k,'#efe6cf'); p.el(x-14*k,y-16*k,14*k,10*k,'#ffffff')
def open_():
    p=P(); p.grad(0,0,W,H,W,H,'#2a1e1b','#1a1210'); p.r(420,90,1270,900,'#b9875a',8); p.r(470,140,1170,800,'#3a2413'); p.grad(490,160,1620,920,1130,760,'#54371f','#6b4728')
    rg=np.random.default_rng(5)
    for i in range(90): x,y=rg.uniform(540,1570),rg.uniform(230,860); a=rg.uniform(0,6); p.line([(x,y),(x+80*math.cos(a),y+50*math.sin(a)),(x+130*math.cos(a+.6),y+90*math.sin(a+.6))],['#b8a47c','#9a875f','#d0bd93'][i%3],9)
    dbell(p,1056,540,1.6); p.shade(1056,540,420,1150,.88); return p.out()
def note():
    p=P(); p.grad(0,0,W,H,W,H,'#2a1e1b','#1a1210'); c=p.c; c.save(); c.translate(1056,520); c.rotate(-.05); c.translate(-1056,-520)
    p.r(566,216,1000,620,'#0d0807'); p.r(550,200,1000,620,'#e6dcc2')
    for y in range(300,800,76): p.r(550,y,1000,2,'#b9c3cf')
    p.tx('Do not answer.',1050,556,150,'#1d2440','Crimson Text',slant=1); c.restore(); p.shade(1056,520,460,1200,.88); return p.out()
def hall():
    p=P(); p.grad(0,0,W,H,W,H,'#0d0f19','#0d0f19'); a,b,c,d=800,1310,240,850
    p.poly([(0,0),(a,c),(a,d),(0,H)],'#171a28'); p.poly([(W,0),(b,c),(b,d),(W,H)],'#131622'); p.poly([(0,H),(a,d),(b,d),(W,H)],'#1f1a1c'); p.poly([(0,0),(a,c),(b,c),(W,0)],'#0a0c14')
    p.r(a,c,b-a,d-c,'#1c2032'); p.r(890,300,330,550,'#07080e'); p.r(906,316,298,534,'#291821')
    p.r(940,350,230,210,'#5f7bb0',0,.5); s='#080b14'; p.el(1055,455,42,50,s); p.poly([(960,560),(980,515),(1130,515),(1150,560)],s); p.r(1005,418,100,14,s); p.r(1015,392,80,32,s,8)
    p.r(985,660,140,34,'#8d6b36',5); p.poly([(906,850),(1204,850),(1420,H),(700,H)],'#2a2830')
    for q in((330,300),(560,360)): p.poly([(q[0],q[1]),(q[0]+110,q[1]+30),(q[0]+110,q[1]+210),(q[0],q[1]+240)],'#0b0d16')
    p.shade(1056,560,330,1150,.88); return p.out()
def peek():
    p=P(); p.r(0,0,W,H,'#050507'); x,y,w,hh=250,300,1612,500
    c=p.c; c.save(); c.rectangle(x,y,w,hh); c.clip(); p.grad(x,y,x+w,y+hh,w,hh,'#1c2a48','#50638a'); p.grad(x,640,x+w,y+hh,w,200,'#a5b7d2','#7f94b6')
    n='#0d1220'; p.poly([(800,300),(1130,300),(1170,470),(760,470)],'#1f2a44'); p.r(958,300,10,170,n)
    for q in(840,985): p.r(q,465,105,215,n); p.r(q-6,655,118,60,'#2b1d16',14); p.poly([(q-26,740),(q-20,690),(q+112,690),(q+112,740)],'#3a271c'); p.r(q-30,732,146,14,'#120c09')
    p.r(1125,300,60,120,'#1f2a44'); box(p,1130,470,.55,'13 Linden Street')
    c.restore(); p.r(x-26,y-26,w+52,26,'#8d6b36'); p.r(x-26,y+hh,w+52,26,'#6d5127'); p.r(x-26,y,26,hh,'#7a5c2e'); p.r(x+w,y,26,hh,'#7a5c2e'); p.shade(1056,550,560,1250,.8); return p.out()
def window():
    p=P(); sky(p,640)
    for i in range(12): house(p,334+i*121,660,106,150+(i*37%4)*11,BOD[i%4],[(),(1,),(),(2,),(),(),(0,),(),(),(2,),(),()][i])
    p.grad(0,658,W,760,W,102,'#8ea3c4','#66799b'); p.grad(0,745,W,H,W,H-745,'#2a364f','#1a2336'); lamp(p,1260,745,.8)
    for r_ in((0,0,190,H),(1922,0,190,H),(0,0,W,90),(0,850,W,340),(1040,0,32,H),(0,440,W,22)): p.r(*r_,'#07070c')
    p.r(130,850,1852,34,'#12121b')
    for s in(0,1):
        for i in range(5): X=(20+i*62) if not s else W-20-i*62-62; p.r(X,0,62,1010-i*14,'#1d1420' if i%2 else '#150e18')
    p.shade(1056,560,520,1300,.75); return p.out()
def vansprite():
    p=P(); p.r(0,0,W,H,'#000000'); van(p,100,400,1); p.el(445,357,16,16,'#fff0c8',1); return p.out()
def black(): z=np.zeros((H,W,3),np.uint8); return z,z
PL=dict(street=street,parcel=parcel,label=label,field=field,house=houseplate,door=door,slot=lambda:door(True),morning=lambda:field(0,True),woman=woman,kitchen=kitchen,open=open_,note=note,hall=hall,peek=peek,window=window,black=black)
