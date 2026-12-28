"""Hand-painted Manila movie billboards. python draw_movies.py [id ...] -> pictures/<id>.png, 2048 x 960 (the 2.133 to 1 of the game's frames)
Lettering and layout are drawn here; the painted figures come from art/<id>.png when present, else a colour block-in is used."""
import os, sys, math, random, glob, subprocess, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); W,H=2048,1024
FONT={os.path.basename(f).split('-latin')[0]:f for f in glob.glob(HERE+'/fonts/*.woff2')}
def T(txt,x,y,size,font,fill='#fff',stroke=None,sw=0,shadow=None,sd=8,rot=0,sx=1,ls=0,anchor='middle',j=1.0,arc=0):
    """One painted line: every letter a little off, as a sign painter leaves it."""
    a=f'data-j="{j}" data-arc="{arc}" font-family="{font}" font-size="{size}" letter-spacing="{ls}" text-anchor="{anchor}"'
    g=f'<g transform="translate({x} {y}) rotate({rot}) scale({sx} 1)">'
    if shadow: g+=''.join(f'<text {a} x="{-k*.7:.1f}" y="{k}" fill="{shadow}" stroke="{shadow}" stroke-width="{sw}" stroke-linejoin="round">{txt}</text>' for k in range(int(sd*1.7),0,-2))
    if stroke: g+=f'<text {a} fill="{stroke}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round">{txt}</text>'
    return g+f'<text {a} fill="{fill}" {"filter="+chr(34)+"url(#brush)"+chr(34) if size>90 else ""}>{txt}</text></g>'
def G(i,*c,x2=0,y2=1): return f'<linearGradient id="{i}" x1="0" y1="0" x2="{x2}" y2="{y2}">'+''.join(f'<stop offset="{k/(len(c)-1)}" stop-color="{v}"/>' for k,v in enumerate(c))+'</linearGradient>'
def R(x,y,w,h,f,rot=0): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" transform="rotate({rot} {x+w/2} {y+h/2})"/>'
def bust(x,y,s,skin,hair,top,long=False,lit=1):
    d=lambda c,k:'#%02x%02x%02x'%tuple(max(0,min(255,int(int(c[i:i+2],16)*k))) for i in(1,3,5))
    h=f'<path d="M-72,-40 C-90,-150 90,-150 72,-40 L{"96,150 L-96,150" if long else "70,10 L-70,10"} Z" fill="{hair}"/>'
    return f'<g transform="translate({x} {y}) scale({s})">{h}<path d="M-190,330 C-180,170 -90,160 -40,130 L40,130 C90,160 180,170 190,330 Z" fill="{top}"/><path d="M-34,60 L34,60 L46,150 Q0,190 -46,150 Z" fill="{d(skin,.72)}"/><path d="M-62,-40 C-66,-110 66,-110 62,-40 C64,40 30,98 0,98 C-30,98 -64,40 -62,-40 Z" fill="{skin}"/><path d="M{10*lit},-90 C{66*lit},-90 {64*lit},-20 {60*lit},-10 C{56*lit},50 {26*lit},98 0,98 C{24*lit},40 {30*lit},-20 {10*lit},-90 Z" fill="{d(skin,.74)}"/><path d="M-66,-30 C-74,-120 74,-124 66,-30 C44,-84 -20,-90 -66,-30 Z" fill="{hair}"/></g>'
def jeep(x,y,s,c='#c8321e'):
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M-300,-150 L190,-160 L200,-128 L-300,-118 Z" fill="#f2c230"/><path d="M-290,-120 L150,-128 L176,-50 L300,-44 L312,40 L-296,44 Z" fill="{c}"/><path d="M-270,-108 L-180,-110 L-180,-52 L-270,-52 Z M-165,-110 L-75,-112 L-75,-52 L-165,-52 Z M-60,-112 L30,-114 L30,-52 L-60,-52 Z M50,-114 L138,-116 L160,-54 L50,-52 Z" fill="#17202e"/><rect x="-296" y="-30" width="470" height="24" fill="#f2c230"/><circle cx="-190" cy="48" r="50" fill="#111"/><circle cx="225" cy="48" r="50" fill="#111"/><circle cx="-190" cy="48" r="22" fill="#bbb"/><circle cx="225" cy="48" r="22" fill="#bbb"/><circle cx="306" cy="-14" r="16" fill="#fff6c0"/></g>'
def balete(x,y,seed):
    r=random.Random(seed); o=[]
    def br(x,y,a,l,w,d):
        if d==0 or w<1.5: return
        X,Y=x+l*math.cos(a),y+l*math.sin(a); o.append(f'<path d="M{x:.0f},{y:.0f} Q{(x+X)/2+r.uniform(-20,20):.0f},{(y+Y)/2+r.uniform(-20,20):.0f} {X:.0f},{Y:.0f}" stroke-width="{w:.1f}"/>')
        if a<0 and r.random()<.5: o.append(f'<path d="M{X:.0f},{Y:.0f} q{r.uniform(-14,14):.0f},{l*.6:.0f} {r.uniform(-20,20):.0f},{l*r.uniform(.8,2.2):.0f}" stroke-width="{max(1.5,w*.2):.1f}"/>')
        for k in range(r.choice((2,2,3))): br(X,Y,a+r.uniform(-.75,.75),l*r.uniform(.68,.9),w*r.uniform(.55,.75),d-1)
    for k in range(7): br(x+r.uniform(-60,60),y,-1.57+r.uniform(-.5,.5),190,64,7)
    for k in range(16): o.append(f'<path d="M{x+r.uniform(-70,70):.0f},{y-120} Q{x+r.uniform(-120,120):.0f},{y-20} {x+r.uniform(-330,330):.0f},{y+90}" stroke-width="{r.uniform(10,34):.0f}"/>')
    return '<g fill="none" stroke="#0b0f12" stroke-linecap="round">'+''.join(o)+'</g>'
def rays(cx,cy,a,b,n=28): return R(0,0,W,H,a)+''.join(f'<path d="M{cx},{cy} L{cx+2600*math.cos(t):.0f},{cy+2600*math.sin(t):.0f} L{cx+2600*math.cos(t+math.pi/n):.0f},{cy+2600*math.sin(t+math.pi/n):.0f} Z" fill="{b}"/>' for t in (2*math.pi*k/n for k in range(n)))
def pencil(x0,x1,c='#6b7280',n=5):
    q=H/n; m=round((x1-x0)/q); d=''.join(f'M{x0+i*q:.0f},0 V{H} ' for i in range(m+1))+''.join(f'M{x0},{k*q:.0f} H{x1} ' for k in range(n+1))+''.join(f'M{x0+i*q:.0f},{k*q:.0f} l{q:.0f},{q:.0f} M{x0+(i+1)*q:.0f},{k*q:.0f} l{-q:.0f},{q:.0f} ' for i in range(m) for k in range(n))
    return f'<path d="{d}" stroke="{c}" stroke-width="1.6" fill="none" opacity=".42"/>'
B={}
# id: (block-in, lettering)
def ink(d,f='none',w=9,c='#1c1716',o=''): return f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {o}/>'
def boy():
    """A grown man (first job, first salary) running from his lola's slipper. Original caricatures."""
    sk,sh,hi='#cf9160','#a5643d','#ecbd8a'
    hat=lambda x,y,n,dx,dy,l,a=.5:''.join(f'<path d="M{x+k*dx},{y+k*dy} l{l},{l*a}" stroke="#1c1716" stroke-width="4" stroke-linecap="round"/>' for k in range(n))
    lola=('<g transform="translate(775 330)">'
     +ink('M-40,320 C-70,350 -110,360 -140,352 L-146,386 C-100,398 -40,390 0,330 Z',sk)+ink('M-138,350 C-160,330 -186,340 -184,362 C-176,392 -150,396 -140,386 Z','#2f7fd0')+ink('M50,320 C70,350 90,365 118,368 L112,402 C70,400 30,370 10,330 Z',sk)+ink('M112,370 C150,352 180,372 176,396 L110,404 Z','#2f7fd0')
     +ink('M-60,330 C-120,200 -90,90 -20,70 L70,70 C130,100 140,210 120,330 Z','#7c4fa3')+''.join(f'<circle cx="{x}" cy="{y}" r="13" fill="#f4c6de"/>' for x,y in((-50,190),(10,150),(70,190),(-20,250),(50,270),(100,250),(-70,290)))
     +ink('M-20,100 C-90,60 -140,-20 -190,-90 L-150,-120 C-100,-50 -50,20 20,60 Z','#7c4fa3')+ink('M-192,-88 C-230,-110 -225,-150 -190,-155 C-160,-160 -140,-130 -150,-112 Z',sk)
     +ink('M-215,-120 C-250,-190 -300,-250 -285,-280 C-262,-305 -225,-280 -200,-230 C-180,-195 -170,-165 -178,-140 Z','#2f7fd0')+ink('M-272,-215 C-240,-205 -222,-225 -218,-252','none',10,'#fff')
     +ink('M70,110 C130,130 170,170 210,150 L222,184 C170,220 110,190 60,170 Z','#7c4fa3')+ink('M208,150 C240,120 262,150 250,175 C240,196 222,192 214,186 Z',sk)
     +ink('M-70,-30 C-100,-130 -30,-190 40,-180 C120,-175 140,-90 110,-20 C95,50 60,85 15,82 C-35,78 -60,30 -70,-30 Z',sk)+'<path d="M60,-60 C110,-60 105,20 62,66 C90,20 85,-20 60,-60 Z" fill="'+sh+'"/>'
     +ink('M-78,-50 C-130,-150 -40,-215 40,-205 C130,-205 160,-110 118,-50 C100,-110 50,-135 0,-128 C-40,-125 -66,-95 -78,-50 Z','#d8d8dc')+ink('M10,-205 C-20,-265 80,-275 70,-205 Z','#d8d8dc')+hat(-50,-130,7,22,-6,-14,-1.6)
     +ink('M-52,-72 L4,-42 M94,-78 L44,-42','none',14)+'<circle cx="-20" cy="-18" r="30" fill="#fff" stroke="#1c1716" stroke-width="9"/><circle cx="62" cy="-18" r="30" fill="#fff" stroke="#1c1716" stroke-width="9"/><circle cx="-12" cy="-14" r="9"/><circle cx="54" cy="-14" r="9"/>'
     +ink('M12,-20 C6,8 8,18 22,18 C36,18 38,8 30,-16','none',8)+ink('M-24,42 C0,26 50,26 70,42 C62,72 -10,74 -24,42 Z','#5b1414')+'<path d="M-4,38 h16 v12 h-16 Z M34,38 h14 v12 h-14 Z" fill="#fff"/>'+hat(-52,14,3,6,12,16)+'</g>')
    man=('<g transform="translate(1275 325)">'
     +ink('M-70,300 C-130,380 -230,380 -290,350 L-300,392 C-230,440 -110,440 -20,370 Z','#2c3e66')+ink('M-296,348 L-330,300 L-372,322 C-350,372 -330,400 -300,396 Z','#241d1b')
     +ink('M20,300 C80,350 160,350 200,390 L236,356 C190,300 110,270 60,250 Z','#2c3e66')+ink('M196,388 C214,420 300,414 304,392 C290,366 250,372 236,352 Z','#241d1b')
     +ink('M-100,320 C-120,200 -90,90 -10,80 L90,86 C140,130 130,240 90,330 Z','#f3f1e8')+'<path d="M70,96 C120,140 110,240 78,318 C100,230 98,160 70,96 Z" fill="#b9bfd0"/>'
     +ink('M14,86 L50,130 L62,250 L34,280 L6,250 L22,130 Z','#d3302a')+ink('M84,110 C150,90 190,40 230,60 L240,20 C290,30 260,100 220,120 C180,150 130,170 100,170 Z','#f3f1e8')+ink('M224,58 C214,20 232,-14 250,0 C268,-28 288,0 280,30 C274,64 246,76 224,58 Z',sk)
     +ink('M-80,120 C-150,130 -180,190 -230,170 L-236,214 C-180,240 -110,210 -76,180 Z','#f3f1e8')+ink('M-232,168 C-262,158 -282,180 -270,204 C-262,222 -244,220 -234,214 Z',sk)
     +ink('M-300,205 h84 v66 h-84 Z','#8a4b24')+ink('M-278,205 C-278,180 -240,180 -240,205','none',8)
     +ink('M-96,-60 C-130,-60 -136,0 -100,8',sk)+ink('M126,-60 C160,-60 166,0 130,8',sk)
     +ink('M-96,-70 C-90,-190 120,-190 126,-70 C132,20 100,100 20,102 C-60,102 -100,30 -96,-70 Z',sk)+'<path d="M70,-90 C140,-70 120,60 40,98 C82,40 92,-20 70,-90 Z" fill="'+sh+'"/><path d="M-70,-80 C-66,-110 -30,-120 -10,-116 C-40,-100 -56,-80 -58,-50 Z" fill="'+hi+'"/><ellipse cx="-50" cy="28" rx="26" ry="15" fill="#e0705a" opacity=".75"/><ellipse cx="86" cy="28" rx="26" ry="15" fill="#d05a48" opacity=".75"/>'
     +ink('M-104,-66 C-140,-160 -80,-220 -20,-200 C10,-250 120,-230 112,-190 C168,-180 150,-100 130,-62 C120,-110 90,-140 40,-128 C-10,-150 -80,-130 -104,-66 Z','#1c1716')+'<path d="M-70,-160 C-50,-186 -20,-184 0,-176 M40,-196 C70,-206 96,-196 104,-176" stroke="#8d8fb0" stroke-width="10" fill="none" stroke-linecap="round"/>'
     +'<ellipse cx="-30" cy="-36" rx="32" ry="40" fill="#fff" stroke="#1c1716" stroke-width="8"/><ellipse cx="62" cy="-36" rx="32" ry="40" fill="#fff" stroke="#1c1716" stroke-width="8"/><circle cx="-46" cy="-30" r="11"/><circle cx="44" cy="-30" r="11"/>'
     +ink('M-66,-96 C-50,-112 -20,-112 -8,-98 M36,-98 C52,-114 84,-110 96,-94','none',12)+ink('M8,-20 C-14,16 -8,28 18,28 C40,28 40,10 28,-16',hi,8)
     +ink('M-34,44 C0,34 50,34 74,44 C66,92 -20,94 -34,44 Z','#5b1414')+'<path d="M-26,46 C0,38 46,38 66,46 L60,58 L-20,58 Z" fill="#fff"/>'+ink('M-22,36 l10,-6 M-2,33 l8,-6 M24,33 l8,-6 M46,34 l8,-5','none',4)
     +''.join(f'<path d="M{x},{y} c-10,18 -10,28 0,30 c12,-2 10,-14 0,-30 Z" fill="#7cc4ee" stroke="#1c1716" stroke-width="4"/>' for x,y in((172,-150),(196,-100),(-150,-140)))+'</g>')
    run=ink('M880,640 h-120 M900,600 h-90 M1000,700 h-160','none',9)+'<path d="M560,716 C800,690 1300,690 1540,716 C1300,742 800,742 560,716 Z" fill="#cfc4b0"/>'
    return R(0,0,W,H,'#ece8dc')+pencil(0,W,n=6)+'<ellipse cx="1000" cy="380" rx="560" ry="350" fill="#f6c93a"/><path d="M470,470 C640,700 1300,760 1540,460 C1440,720 620,760 470,470 Z" fill="#ef8a2c"/>'+run+lola+man
B['boy']=(boy(),
 T('SINELAS FILMS presents','245','90',44,'oswald','#1c1716')+T('BENJO','245','215',112,'chango','#fff','#1c1716',16,'#1c1716',14,sx=.86)+T('TUKSUHIN','245','302',75,'chango','#fff','#1c1716',14,'#1c1716',12,sx=.82)+T('unang suweldo...','235','440',58,'kaushan-script','#b3140f',rot=-3)+T('unang pag-ibig...','235','520',58,'kaushan-script','#b3140f',rot=-3)+T('unang upa!','235','600',62,'kaushan-script','#b3140f',rot=-3)
 +T('at si','1800','90',44,'oswald','#1c1716')+T('DONYA','1795','215',108,'chango','#fff','#1c1716',16,'#1c1716',14,sx=.84)+T('LUCRING','1795','302',82,'chango','#fff','#1c1716',14,'#1c1716',12,sx=.82)+T('bilang LANDLADY','1795','385',56,'passion-one','#1c1716')+T('KIKO BUTETE','1800','462',60,'passion-one','#1c1716')+T('MARIVIC SUMBONG','1800','524',60,'passion-one','#1c1716')
 +T('BOY BASTOS','1024','872',240,'passion-one','#ffd21f','#c2140f',30,'#1c1716',26,sx=1.06,ls=12,rot=-1)
 +T('“Malinis ang isip ko. KAYO ang marumi!”','700','990',60,'kaushan-script','#1c1716')+T('Direksyon: ANGEL D. MAKULIT','1640','988',48,'passion-one','#1c1716'))
B['tagulan']=(G('a','#16305e','#2f6f9e','#e58a5a')+R(0,0,W,H,'url(#a)')+''.join(f'<path d="M{x},1024 V{y} H{x+150} V1024 Z" fill="#122548"/>' for x,y in((0,420),(160,520),(330,360),(1050,480),(1220,560)))+bust(470,430,2.3,'#dba078','#140e10','#a8203a',True)+bust(900,480,2.2,'#b97d52','#100d0d','#e8e4da',lit=-1),
 T('VILMA ROSA AMIHAN','1540','120',84,'bebas-neue','#ffe27a')+T('RICO MADRIGALEJO','1540','205',84,'bebas-neue','#ffe27a')+T('Tag-ulan','1530','440',250,'lobster','#fff','#c2185b',26,'#101a3a',14,rot=-5)+T('SA ESCOLTA','1530','610',134,'alfa-slab-one','#ffd23a','#101a3a',18)+T('“Hanggang kailan ka maghihintay sa sinehan?”','1540','720',50,'kaushan-script','#fff')+R(1090,770,900,84,'#c2185b')+T('NGAYONG AGOSTO 14 NA!','1540','834',68,'anton','#fff',ls=4)+T('Direksyon: LUALHATI B. MARAMOT  •  TALA PICTURES','1540','940',42,'oswald','#fff','#101a3a',10))
B['balete']=(G('a','#0e2a2c','#2d6b4c','#b7c94a')+R(0,0,W,H,'url(#a)')+'<circle cx="640" cy="330" r="210" fill="#f3efb0"/>'+balete(620,860,5)+R(0,930,W,94,'#0b0f12')+'<path d="M900,940 C880,820 905,740 930,700 C915,660 960,640 975,680 C1000,740 1030,840 1010,940 Z" fill="#e8eee0"/><path d="M925,700 C905,650 985,630 985,700 L1000,820 L960,720 L925,820 Z" fill="#0b0f12"/>',
 T('HUWAG KANG LILINGON...','1500','130',84,'bebas-neue','#f3efb0',ls=6)+T('BALETE','1500','400',300,'creepster','#d9130f','#0b0f12',26,ls=6)+T('SA IKA-13 KANTO','1510','540',118,'creepster','#f3efb0','#0b0f12',14)+T('MARICAR DAPITHAPON • JOJO AGIMAT','1500','660',56,'oswald','#fff','#0b0f12',12)+T('at ang batang si TINTIN MUNTINLUPA','1500','730',50,'oswald','#fff','#0b0f12',12)+R(1120,780,770,96,'#d9130f',1)+T('HATINGGABI NG NOB. 1','1505','854',76,'anton','#fff',rot=1)+T('Direksyon: PENDONG PANGIL  •  LAGIM FILMS','1500','968',44,'oswald','#f3efb0'))
B['itlog']=(rays(620,560,'#ffd91f','#ff9d1c')+'<ellipse cx="600" cy="930" rx="640" ry="150" fill="#24211f"/><ellipse cx="600" cy="905" rx="570" ry="105" fill="#3d3835"/><path d="M1160,890 L1500,840 L1510,890 L1170,950 Z" fill="#24211f"/>'+bust(270,560,1.6,'#c98a5a','#1b1210','#1e8f4e')+bust(940,560,1.6,'#d9a070','#1b1210','#2456c4',lit=-1)+bust(600,480,2.0,'#b97848','#1b1210','#e23a2a'),
 T('TATLONG','1470','215',146,'chango','#e2231a','#fff',26,'#5a0d08',12,rot=-4)+T('ITLOG','1480','445',222,'chango','#fff','#1b4fc0',28,'#0d2255',14,rot=3)+T('isang kawali!','1510','620',150,'lobster','#1b1210',rot=-3)+T('DODONG PALABOK • BENTOT KALAMANSI','1510','730',54,'passion-one','#b3140f')+T('at BABALU BABAERO','1510','790',54,'passion-one','#b3140f')+R(1400,850,560,120,'#e2231a',-3)+T('PASKO NA!','1680','944',98,'bangers','#fff',rot=-3,ls=4))
B['dambuhala']=(G('a','#31104c','#b02a5a','#ff9a2e')+R(0,0,W,H,'url(#a)')+''.join(f'<path d="M{x},760 V{y} H{x+w} V760 Z" fill="#2a1038"/>' for x,y,w in((0,560,120),(130,480,90),(240,600,140),(1180,560,120),(1320,500,100),(1440,590,130),(1600,520,110),(1730,600,140),(1890,540,158)))+'<path d="M170,800 C200,560 330,380 520,330 L700,250 L1120,330 L1140,370 L760,430 L1060,560 L1040,600 L700,560 C640,640 700,740 720,800 Z" fill="#3c7a34"/><path d="M700,250 L1120,330 L1140,370 L760,430 Z" fill="#58a045"/>'+''.join(f'<path d="M{x},{352+(x-780)*.07:.0f} l18,56 l18,-54 Z" fill="#fff8dc"/>' for x in range(790,1110,44))+''.join(f'<path d="M{x},{520+(x-780)*.17:.0f} l16,-54 l18,58 Z" fill="#fff8dc"/>' for x in range(790,1030,44))+'<circle cx="668" cy="306" r="26" fill="#ffe21f"/><ellipse cx="672" cy="306" rx="6" ry="22" fill="#111"/>'+R(0,780,W,244,'#1d4a5c')+'<path d="M380,800 q60,-40 120,0 M900,810 q60,-40 120,0" stroke="#bfe6e0" stroke-width="12" fill="none"/>',
 T('DAMBUHALA','1375','215',204,'bowlby-one','#ffe21f','#c2140f',30,'#25081a',16,sx=.82,rot=-3)+T('NG ILOG PASIG','1560','420',120,'anton','#fff','#25081a',18,rot=-3,ls=4)+T('NAGISING. NAGUTOM. NAGALIT.','1024','885',84,'bebas-neue','#ffe21f',ls=8)+T('RAMON TAGA-ILOG • LIGAYA MANDALUYONG • DR. EXEQUIEL BUWAYAN  |  Direksyon: ISHMAEL TILAPIA','1024','960',44,'oswald','#fff')+R(1640,640,340,110,'#c2140f',-5)+T('HUNYO 12','1810','722',84,'anton','#fff',rot=-5))
B['diwata']=(G('a','#0b3a6e','#1fa3b8','#ffb347')+R(0,0,W,H,'url(#a)')+'<path d="M60,1024 L460,360 L700,360 L1180,1024 Z" fill="#33203a"/><path d="M460,360 L700,360 L660,470 L620,400 L590,560 L540,420 L500,500 Z" fill="#ff4a1c"/><path d="M480,350 C380,120 520,60 600,20 C760,60 800,180 690,350 Z" fill="#ff8a2a"/>'+bust(640,520,1.9,'#d99a6c','#120c10','#f0c020',True)+'<path d="M480,430 L800,430 L770,390 L720,412 L640,340 L560,412 L510,390 Z" transform="translate(0 -70)" fill="#ffd93a"/><path d="M1000,880 L1050,240 L1070,240 L1060,880 Z" fill="#eef"/>',
 T('Mula sa komiks na sinubaybayan ng sambayanan!','1530','110',50,'oswald','#fff')+T('DIWATA','1520','335',250,'racing-sans-one','#ffe03a','#b0140e',28,'#06203c',18,rot=-4,ls=4)+T('NG','1130','500',100,'anton','#fff','#06203c',14)+T('BULKAN','1590','545',196,'racing-sans-one','url(#t)','#fff',24,'#06203c',16,rot=-4)+G('t','#ff2a12','#ff9a1c')+T('AURORA TALISAY','1530','700',110,'bebas-neue','#fff','#06203c',10)+T('LEON BAGWIS • ESTRELLA HIMAGSIK • PEPITO UNGGOY','1530','775',46,'oswald','#fff')+R(1100,820,870,82,'#b0140e')+T('SA LAHAT NG SINEHAN MAYO 1','1535','882',62,'anton','#fff',ls=3)+T('BATHALA PRODUCTIONS','1530','970',50,'bowlby-one','#06203c'))
B['verdict']=(G('a','#0a0c12','#1a2740','#3b5c86')+R(0,0,W,H,'url(#a)')+''.join(f'<path d="M{x},1024 L{x+260},0" stroke="#27426b" stroke-width="{w}"/>' for x,w in((0,8),(180,3),(420,14),(700,4),(980,8)))+'<g transform="translate(520 500)"><path d="M-170,-120 C-170,-330 170,-330 170,-120 L150,120 L80,220 L-80,220 L-150,120 Z" fill="#8b98a8"/><path d="M0,-280 C150,-280 170,-180 170,-120 L150,120 L80,220 L0,220 Z" fill="#4a5666"/><path d="M-150,-70 L150,-70 L138,0 L-138,0 Z" fill="#0a0c12"/><path d="M-120,-46 H120 V-26 H-120 Z" fill="#ff2418"/><path d="M-70,110 H70 M-64,140 H64 M-54,170 H54" stroke="#0a0c12" stroke-width="12"/><path d="M-420,524 C-400,300 -200,260 -90,220 L90,220 C200,260 400,300 420,524 Z" fill="#5f6d7e"/></g>',
 T('OPENS JULY 9','1500','120',100,'anton','#ffd21f',ls=8)+T('BRICK STALLARD','1500','250',120,'bebas-neue','#e2231a',ls=8)+R(1060,300,900,340,'#0a0c12')+T('IRON','1510','460',170,'league-gothic','#fff',ls=22,sx=1.5)+T('VERDICT 2','1510','620',170,'league-gothic','#fff',ls=10,sx=1.5)+R(1060,660,900,94,'#e2231a')+T('THE MACHINE APPEALS','1510','735',76,'anton','#fff',ls=4)+T('DISTRIBUTED BY','1510','850',44,'oswald','#fff')+T('COLOSSUS PICTURES','1510','930',74,'bebas-neue','#ffd21f',ls=6))
B['kamao']=(rays(600,480,'#d8201a','#ef5a1e',22)+bust(600,500,2.4,'#dca06c','#0f0c0c','#f4c51c')+'<path d="M820,840 L1010,520 L1100,600 L960,900 Z" fill="#dca06c"/><circle cx="1070" cy="520" r="92" fill="#e8b07c"/><path d="M110,1000 L190,560 L270,560 L300,1000 Z" fill="#f4c51c"/>',
 T('MULA SA HONG KONG!','1560','120',92,'anton','#fff','#1a0808',12,ls=4)+T('KAMAO','1570','390',280,'bangers','#ffe21f','#1a0808',30,'#7a0c08',16,rot=-6,ls=10)+T('NG MAMI MASTER','1580','540',126,'bangers','#fff','#1a0808',20,rot=-6,ls=4)+T('LIM TEK SAN','1570','690',110,'bebas-neue','#ffe21f','#1a0808',10,ls=6)+T('Isang mangkok. Sandaang kaaway.','1570','775',60,'kaushan-script','#fff')+R(1180,820,780,90,'#1a0808',-1)+T('DOBLE PROGRAMA • P35 LANG','1570','890',64,'anton','#ffe21f',rot=-1)+T('GINTONG DRAGON FILMS','1570','985',46,'bowlby-one','#1a0808'))
BRUSH='<defs><filter id="brush" x="-5%" y="-5%" width="110%" height="110%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".05 .009" numOctaves="3" seed="4" result="n"/><feColorMatrix in="n" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.5 0 0 0 .22" result="a"/><feComposite in="SourceGraphic" in2="a" operator="in"/></filter></defs>'
def campus():
    r=random.Random(9); o=G('a','#1d6f8c','#6fb0a8','#f6b65a','#ee6a4a')+R(0,0,W,H,'url(#a)')
    o+='<circle cx="600" cy="560" r="235" fill="#ffe27a"/><circle cx="600" cy="560" r="185" fill="#fff3b8"/>'
    o+=''.join(f'<path d="M{x},{y} q{w*.25:.0f},-{h} {w*.5:.0f},-{h*.6:.0f} q{w*.3:.0f},-{h*.4:.0f} {w*.5:.0f},{h*.6:.0f} Z" fill="{c}"/>' for x,y,w,h,c in((60,300,420,50,'#f9d79a'),(760,250,460,56,'#f7c58c'),(1300,170,560,60,'#8cc4bc')))
    o+=''.join(f'<ellipse cx="{x}" cy="{690+r.uniform(-14,14):.0f}" rx="{r.uniform(60,120):.0f}" ry="{r.uniform(34,70):.0f}" fill="#7d4a5a"/>' for x in range(-20,2100,105))
    o+=jeep(1010,712,.34)+R(0,725,W,300,'#5f8a3c')+'<path d="M0,770 C500,730 900,760 2048,735 V1024 H0 Z" fill="#4a7434"/>'
    # acacia framing the left and top
    o+='<path d="M60,1024 C110,800 70,640 110,470 C60,400 -20,360 -60,330 L-60,280 C30,320 90,350 130,410 C150,340 220,270 330,210 L350,236 C260,300 190,370 180,470 C170,650 200,820 250,1024 Z" fill="#3a2323"/>'
    for cx,cy,rx,ry,n in((90,150,330,120,90),(420,90,330,90,80),(800,30,340,54,60)):
        for k in range(n):
            a,q=r.uniform(0,6.28),r.random()**.5; o+=f'<ellipse cx="{cx+rx*q*math.cos(a):.0f}" cy="{cy+ry*q*math.sin(a):.0f}" rx="{r.uniform(26,62):.0f}" ry="{r.uniform(12,26):.0f}" fill="{r.choice(("#23482f","#2f5f38","#1b3a2a","#4c7a3a","#7d9a3e"))}"/>'
    # couple from behind on a bench
    sk,sd='#c98a5a','#9c5f3c'
    o+='<path d="M452,585 C480,560 520,560 540,585 L552,640 L440,640 Z" fill="'+sd+'"/><path d="M360,860 C350,700 390,640 460,622 L536,622 C600,640 640,700 636,860 Z" fill="#2f5fa8"/><path d="M560,632 C610,650 642,710 636,860 L584,860 C600,780 596,700 560,632 Z" fill="#f08a5a"/>'
    o+=''.join(f'<path d="M{x},{640-abs(x-498)*.12+10:.0f} L{x-(498-x)*.25:.0f},860" stroke="#1d3f78" stroke-width="7"/>' for x in(420,460,500,540))+''.join(f'<path d="M{372 if y>700 else 384},{y} H{590 if y>700 else 580}" stroke="#1d3f78" stroke-width="6"/>' for y in(700,760,820))
    o+='<path d="M424,520 C410,430 450,390 500,390 C560,390 590,430 574,520 C566,575 540,606 498,606 C456,606 432,575 424,520 Z" fill="#17110f"/><path d="M556,420 C586,460 580,540 548,584 C562,530 566,470 556,420 Z" fill="#a8623a"/><path d="M418,505 q-20,4 -12,36 q8,20 24,14 Z M578,505 q20,4 12,36 q-8,20 -24,14 Z" fill="'+sk+'"/>'
    o+='<g transform="translate(14 -14) rotate(24 380 800)"><path d="M150,786 H380 V812 H150 Z" fill="#4a2a18"/><path d="M92,776 L156,782 V816 L92,824 Z" fill="#2a1610"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="#f2e3b0"/>' for x in(106,124,142) for y in(770,830))+''.join(f'<path d="M{x},786 V812" stroke="#d8c48a" stroke-width="3"/>' for x in range(176,372,24))+'</g><path d="M344,730 C318,736 306,760 320,782 C336,796 362,780 372,756 Z" fill="'+sk+'"/>'
    o+='<path d="M640,860 C636,730 670,668 730,650 L806,650 C866,668 892,730 890,860 Z" fill="#f4ead2"/><path d="M836,664 C876,690 894,750 890,860 L850,860 C864,790 860,720 836,664 Z" fill="#f6a070"/>'
    o+='<path d="M694,540 C680,440 716,410 764,410 C824,410 850,450 840,540 C850,640 862,720 846,790 C800,812 726,812 684,790 C668,720 690,620 694,540 Z" fill="#1d1210"/><path d="M822,450 C846,520 842,660 846,780 C826,700 830,540 822,450 Z" fill="#b8683c"/>'+''.join(f'<path d="M{x},{470} C{x-6},580 {x+8},690 {x-2},792" stroke="#4a2c24" stroke-width="5" fill="none"/>' for x in(722,746,772,798))+'<path d="M690,482 C730,452 806,452 842,484 L842,506 C800,476 734,476 690,506 Z" fill="#d9304f"/>'
    o+=''.join(R(290,y,680,34,c) for y,c in((800,'#7a4a2a'),(850,'#8a5630'),(900,'#6b3f24')))+R(330,790,30,234,'#4a2a18')+R(900,790,30,234,'#4a2a18')
    # the thesis
    o+='<g transform="rotate(-4 1040 860)">'+''.join(f'<path d="M985,{y} h120 v9 h-120 Z" fill="{c}"/>' for y,c in zip(range(880,800,-10),('#fff','#d9d2bd')*4))+R(985,796,120,14,'#a8232a')+'</g>'+R(960,892,180,20,'#6b3f24')+R(985,905,22,119,'#4a2a18')+R(1095,905,22,119,'#4a2a18')
    o+=''.join(f'<path d="M{x},{y} l58,{a} l-12,44 l-58,{-a} Z" fill="#fff8e6" stroke="#8a7a60" stroke-width="3"/>' for x,y,a in((930,600,-16),(1010,500,14),(960,400,-10)))
    return o
B['ligaya']=(campus(),
 T('LUNINGNING ALCARAZ','1590','120',84,'bebas-neue','#fff','#5a1430',12,ls=3)+T('DINDO TORPE','1590','205',84,'bebas-neue','#fff','#5a1430',12,ls=3)
 +T('Ligaya','1560','478',318,'lobster','#ffe03a','#c2185b',30,'#4a0f2c',20,rot=-6)
 +T('Isang gitara. Isang tesis. Isang tanong.','1580','640',56,'kaushan-script','#fff','#5a1430',10)
 +R(1200,682,740,88,'#c2185b',-1)+T('SIMULA PEBRERO 14!','1570','750',70,'anton','#fff',ls=4,rot=-1)
 +T('kasama sina CHUCHAY PALIGOY • BONG WALANG-PASOK','1590','842',42,'oswald','#fff','#1f3a1c',9)+T('Direksyon: AMADO K. HARANA','1590','895',42,'oswald','#fff','#1f3a1c',9)+T('SUNKEN GARDEN PICTURES','1590','972',46,'bowlby-one','#ffe03a','#1f3a1c',10))
def payday():
    r=random.Random(21); K='#1c1716'; o=rays(560,400,'#0f7a55','#159a68',26)+G('gl','#fffbe0','#ffe27a')+'<circle cx="560" cy="400" r="345" fill="#ffd93a" opacity=".55"/><circle cx="560" cy="400" r="285" fill="#fff3b0" opacity=".8"/>'
    # the machine, a made-up one, with wings
    for d in(1,-1): o+=f'<g transform="translate({560+d*165} 400) scale({d} 1)">'+''.join(ink(f'M0,{y} C{90+w},{y-120} {190+w},{y-130} {230+w},{y-90} C{170+w},{y-60} {100+w},{y+10} 0,{y+46} Z','#fff',8) for y,w in((60,-60),(10,-20),(-40,30)))+'</g>'
    o+=ink('M385,170 H735 V740 H385 Z','#2b5fb8',10)+ink('M385,170 H735 V245 H385 Z','#d3302a',10)+ink('M425,275 H695 V430 H425 Z','#bff0d0',9)+ink('M425,520 H695 V562 H425 Z','#15222e',9)+ink('M450,455 H560 V498 H450 Z','#dfe4ee',6)+ink('M600,455 H690 V498 H600 Z','#dfe4ee',6)
    o+=''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="{K}"/>' for x in(618,644,670) for y in(468,484))
    o+=T('ATM','560','232',66,'passion-one','#fff',ls=14,j=.4)+T('MERON','560','345',70,'passion-one','#0b5a3a',j=.4)+T('NA!','560','412',74,'passion-one','#d3302a',j=.4)+f'<ellipse cx="560" cy="100" rx="130" ry="30" fill="none" stroke="#ffd21f" stroke-width="18"/>'
    bill=lambda x,y,a,k:f'<g transform="translate({x} {y}) rotate({a}) scale({k})"><path d="M-58,-26 Q-20,-40 0,-28 T58,-28 L58,26 Q20,14 0,26 T-58,28 Z" fill="{r.choice(("#f2c65a","#e88aa8","#8fc4ee","#c9a4e0"))}" stroke="{K}" stroke-width="6"/><circle cx="0" cy="-1" r="15" fill="#fff6d8" stroke="{K}" stroke-width="4"/><path d="M-3,8 V-10 H3 Q9,-5 3,0 H-3 M-9,-7 H10 M-9,-2 H10" stroke="{K}" stroke-width="2.6" fill="none"/></g>'
    o+=ink('M470,545 H650 V600 H470 Z','#f2c65a',7)+''.join(bill(*p) for p in((120,110,-20,1.1),(245,205,25,.9),(90,330,12,1),(1000,120,18,1.1),(880,215,-24,.9),(1050,330,-12,1),(300,70,-8,.8),(810,70,14,.8),(1010,470,30,.85),(150,470,-28,.85)))
    # payday crowd from behind
    def who(x,y,k,top,hair,kind,arms=1):
        sk=r.choice(('#c98a5a','#b97848','#dba078')); g=f'<g transform="translate({x} {y}) scale({k})">'
        if arms: g+=''.join(ink(f'M{d*78},120 C{d*130},40 {d*140},-60 {d*120},-140 L{d*78},-140 C{d*92},-60 {d*80},20 {d*30},90 Z',top,8)+''.join(f'<path d="M{d*99+q},-168 L{d*99+q*1.75},{-222-e}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>' for c,w in((K,25),(sk,12)) for q,e in((-21,0),(-7,14),(7,16),(21,2)))+f'<path d="M{d*99-d*18},-150 L{d*99-d*50},-182" stroke="{K}" stroke-width="26" stroke-linecap="round"/>'+ink(f'M{d*99-26},-138 L{d*99-32},-176 Q{d*99},-190 {d*99+32},-176 L{d*99+26},-138 Z',sk,8)+f'<path d="M{d*99-d*12},-154 L{d*99-d*50},-182" stroke="{sk}" stroke-width="13" stroke-linecap="round"/>' for d in(1,-1))
        g+=ink('M-110,330 C-122,170 -90,90 -34,76 L34,76 C90,90 122,170 110,330 Z',top,9)+ink('M-30,40 H30 V84 Q0,100 -30,84 Z',sk,7)
        if kind=='long': g+=ink('M-66,-10 C-80,-120 80,-120 66,-10 C74,60 80,120 62,170 C20,184 -20,184 -62,170 C-80,120 -74,60 -66,-10 Z',hair,8)
        else: g+=ink('M-62,0 C-70,-16 -84,0 -72,26 L-58,30 Z M62,0 C70,-16 84,0 72,26 L58,30 Z',sk,6)+ink('M-62,-10 C-72,-112 72,-112 62,-10 C64,40 34,66 0,66 C-34,66 -64,40 -62,-10 Z',hair,8)
        if kind=='bald': g+='<ellipse cx="0" cy="-30" rx="40" ry="36" fill="'+sk+'"/>'
        if kind=='bun': g+=ink('M-28,-84 C-40,-140 40,-140 28,-84 Z',hair,8)
        if kind=='cap': g+=ink('M-68,-10 C-74,-118 74,-118 68,-10 Q0,14 -68,-10 Z','#f2c230',8)
        return g+'</g>'
    for a in((130,790,.86,'#8a4fa3','#17110f','long'),(330,770,.82,'#e8e4da','#17110f','x'),(800,770,.82,'#e07a2a','#17110f','cap'),(995,790,.86,'#d6457a','#2a1a14','bun')): o+=who(*a)
    for a in((30,905,1.05,'#2c6fb8','#17110f','cap'),(245,900,1.1,'#d3302a','#17110f','bun'),(470,890,1.1,'#f1ece0','#2a1a14','bald'),(700,895,1.1,'#e8b32a','#17110f','long'),(925,905,1.08,'#2f8f7a','#17110f','x')): o+=who(*a)
    return o
B['sweldo']=(payday(),
 T('JUN PALUGI • TESSIE UTANG','1590','82',60,'bebas-neue','#fff',K0:='#10241c',10,ls=2)
 +T('THANK GOD','1580','240',186,'passion-one','#fff',K0,16,K0,16,rot=-3,ls=4)+T('It’s','1570','385',138,'lobster','#ffd21f',K0,16,rot=-5)
 +T('SWELDO!','1580','600',258,'passion-one','#ffd21f','#d3302a',28,K0,24,rot=-3,ls=2)
 +T('Dumating. Dumaan. Nawala.','1590','712',68,'kaushan-script','#fff',K0,12)+R(1190,745,800,94,'#d3302a',-1)+T('TUWING KINSENAS AT KATAPUSAN!','1590','814',57,'anton','#fff',ls=2,rot=-1)
 +T('at si BOSS DELAY bilang “Next week na lang”','1590','890',42,'oswald','#fff',K0,9)+T('Direksyon: PETSA D. PELIGRO','1590','942',42,'oswald','#fff',K0,9)+T('13TH MONTH PICTURES','1590','1000',42,'bowlby-one','#ffd21f',K0,9))
# lettering-only boards: two pale canvases hung side by side
B['letra']=(R(0,0,1018,H,'#dfe4ee')+R(1030,0,1018,H,'#dbe8d6')+R(1018,0,12,H,'#1a1a1a')+pencil(0,1018)+pencil(1030,2048),
 T('BISTADO','500','330',230,'passion-one','#d9252b',rot=-3,ls=6)+T('KA','235','765',330,'passion-one','#f08c1e','#1d1f24',14,'#1d1f24',30,rot=-3)+T('NA!','715','740',330,'passion-one','#f08c1e','#1d1f24',14,'#1d1f24',30,rot=-3)+T('NGAYON SA SINEHANG ITO','510','930',76,'bebas-neue','#1d1f24',ls=8)
 +T('PUSO','1540','440',430,'passion-one','#d32f45','#1d1f24',14,'#1d1f24',30,rot=-2)+T('SA TRICYCLE','1540','680',196,'passion-one','#1d1f24',rot=-2)+T('DOBLE PROGRAMA • TULOY-TULOY','1540','880',84,'bebas-neue','#d9252b',ls=4))
from fontTools.ttLib import TTFont
_F={}
def wid(txt,font,size,ls=0):
    if font not in _F:
        f=TTFont(FONT[font]); _F[font]=(f.getBestCmap(),f['hmtx'],f['head'].unitsPerEm)
    c,h,u=_F[font]; return sum(h[c.get(ord(ch),'.notdef') if ord(ch) in c else '.notdef'][0] for ch in txt)*size/u+ls*len(txt)
def F(txt,x,y,w,font,fill='#fff',stroke=None,sw=0,shadow=None,sd=8,rot=0,mx=999,ls=0,sx=1):
    """Lettering fitted to a width, never taller than mx."""
    s=min(mx,(w-sw)/(wid(txt,font,100,0)/100*sx+ls*len(txt)/100)); return T(txt,x,y,round(s),font,fill,stroke,sw,shadow,sd,rot,sx,round(ls*s/100))
K='#1c1716'
def poly(p,f,w=0): return f'<polygon points="{" ".join(f"{a},{b}" for a,b in p)}" fill="{f}"'+(f' stroke="{K}" stroke-width="{w}" stroke-linejoin="round"' if w else '')+'/>'
def star(cx,cy,r1,r2,n,f,w=8,a0=0): return poly([(round(cx+(r1 if k%2 else r2)*math.cos(a0+math.pi*k/n)),round(cy+(r1 if k%2 else r2)*math.sin(a0+math.pi*k/n))) for k in range(2*n)],f,w)
def ulo(x,y,k,sk,hair,kind='',look=0):
    """A rough comic head, front on."""
    g=f'<g transform="translate({x} {y}) scale({k})">'+ink('M-96,-60 C-130,-60 -136,0 -100,8 Z M96,-60 C130,-60 136,0 100,8 Z',sk)+ink('M-98,-70 C-92,-190 92,-190 98,-70 C104,20 70,104 0,106 C-70,104 -104,20 -98,-70 Z',sk)+'<path d="M44,-120 C116,-90 100,50 10,102 C62,40 70,-40 44,-120 Z" fill="#000" opacity=".2"/>'
    if kind!='kalbo': g+=ink('M-104,-62 C-130,-170 -60,-214 0,-208 C70,-214 130,-170 104,-62 C96,-116 60,-136 0,-130 C-60,-136 -96,-116 -104,-62 Z',hair)
    if kind=='pusod': g+=ink('M-26,-204 C-40,-270 40,-270 26,-204 Z',hair)
    if kind=='cap': g+=ink('M-108,-96 C-108,-230 108,-230 108,-96 Z','#2456c4')+ink('M-112,-96 H150 C150,-70 60,-74 -112,-74 Z','#1a3f94')
    g+=''.join(f'<ellipse cx="{e}" cy="-36" rx="25" ry="29" fill="#fff" stroke="{K}" stroke-width="8"/><circle cx="{e+look*10}" cy="-32" r="10"/>' for e in(-42,42))+ink('M-74,-84 L-20,-74 M74,-84 L20,-74','none',13)+ink('M-14,-14 C-26,16 -8,24 0,24 C10,24 26,16 14,-14','none',8)
    if kind in('pusod','bigote'): g+=ink('M0,36 C-30,26 -56,40 -74,66 C-40,62 -16,58 0,48 C16,58 40,62 74,66 C56,40 30,26 0,36 Z',hair,6)
    return g+ink('M-36,62 C-10,72 10,72 36,62 C24,92 -24,92 -36,62 Z','#5b1414',7)+'</g>'

# 1 LIGAYA: title across the sky, couple dead centre, band along the foot
_c=campus(); _k=_c.index('<path d="M452,585'); _bg=_c[:_k].replace('cx="600" cy="560"','cx="1000" cy="600"').replace('translate(1010 712)','translate(1690 716)'); _fg=_c[_k:]
B['ligaya']=(_bg+f'<g transform="translate(455 130) scale(.9)">{_fg}</g>',
 F('Ligaya',1010,252,800,'lobster','#ffe03a','#c2185b',32,'#4a0f2c',22,rot=-4,mx=290)+T('LUNINGNING','250','655',76,'bebas-neue','#fff','#5a1430',12)+T('ALCARAZ','250','728',76,'bebas-neue','#fff','#5a1430',12)
 +T('DINDO','1800','500',78,'bebas-neue','#fff','#5a1430',12)+T('TORPE','1800','575',78,'bebas-neue','#fff','#5a1430',12)+T('kasama sina CHUCHAY PALIGOY','1800','665',38,'oswald','#fff',K,11)+T('at BONG WALANG-PASOK','1800','715',38,'oswald','#fff',K,11)
 +R(-10,910,2068,120,'#c2185b')+T('Isang gitara. Isang tesis. Isang tanong.','440','988',52,'kaushan-script','#ffe9a8')+T('SIMULA PEBRERO 14!','1230','992',70,'anton','#fff',ls=4)+T('SUNKEN GARDEN','1800','964',32,'bowlby-one','#ffe03a')+T('PICTURES','1800','1004',32,'bowlby-one','#ffe03a'))

# 2 SWELDO: the queue runs the whole width, machine on the right, title over the heads
def payday2():
    r=random.Random(5); a=payday(); i=a.index('<circle cx="560" cy="400" r="345"'); j=a.index('<g transform="translate(130 790)'); m=a[i:j]; o=rays(1560,400,'#0f7a55','#159a68',26)+f'<g transform="translate(1000 0)">{m}</g>'
    one=a[j:]; o+=f'<g transform="translate(-30 60)">{one}</g><g transform="translate(1000 60)">{one}</g>'; return o
B['sweldo']=(payday2(),
 T('ATM','1478','284',62,'passion-one','#fff',ls=16,j=.3)+T('MERON','1492','462',74,'passion-one','#0b5a3a',j=.3)+T('NA!','1488','542',84,'passion-one','#d3302a',j=.3)
 +T('JUN PALUGI  •  TESSIE UTANG  •  at si BOSS DELAY','530','84',42,'oswald','#fff',K,9)+F('THANK GOD',540,242,880,'passion-one','#fff',K,16,K,16,rot=-3,ls=2)
 +T('It’s','178','488',212,'lobster','#fff','#d3302a',30,K,16,rot=-3)+F('SWELDO!',682,461,720,'passion-one','#ffd21f','#d3302a',26,K,22,rot=-3)+T('Dumating. Dumaan. Nawala.','600','556',58,'kaushan-script','#fff',K,14)
 +R(-10,922,2068,110,'#d3302a')+T('TUWING KINSENAS AT KATAPUSAN!','560','978',52,'anton','#fff',ls=3)+T('Direksyon: PETSA D. PELIGRO  •  13TH MONTH PICTURES','1560','974',37,'oswald','#ffe9a8'))

# 3 TAG-ULAN: two profiles at the edges, everything else in the rain between them
def mukha(sk,rim,hair,long):
    s='<path d="M-60,-20 L240,20 C262,90 276,140 270,196 C268,220 284,250 326,300 C330,318 310,328 290,330 C306,344 316,352 306,368 L292,374 C308,384 310,402 292,414 C284,424 292,440 294,462 C292,500 250,520 176,512 C168,580 190,640 260,690 L340,790 H-60 Z" fill="'+sk+'"/><path d="M240,20 C262,90 276,140 270,196 C268,220 284,250 326,300 C330,318 310,328 290,330 C306,344 316,352 306,368 L292,374 C308,384 310,402 292,414 C284,424 292,440 294,462 C292,490 270,506 240,512 C264,480 262,440 262,410 C250,340 280,320 262,280 C238,230 246,120 214,20 Z" fill="'+rim+'"/>'
    s+=f'<path d="M176,232 C196,250 222,250 240,236" stroke="{K}" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M168,{186 if long else 180} C194,168 222,168 244,178" stroke="{K}" stroke-width="{9 if long else 17}" fill="none" stroke-linecap="round"/><path d="M306,368 C290,366 276,368 264,376" stroke="#7a1f2a" stroke-width="{12 if long else 6}" fill="none"/>'
    s+=(f'<path d="M-60,-70 C120,-120 262,-60 258,70 C220,60 180,90 160,150 C150,210 130,260 120,330 C110,470 150,560 96,800 H-60 Z" fill="{hair}"/><path d="M60,-60 C130,60 60,300 70,780" stroke="#6b4a6e" stroke-width="12" fill="none"/>' if long else f'<path d="M-60,-70 C120,-130 276,-80 268,60 C220,50 170,70 150,120 L140,220 L110,250 L60,430 H-60 Z" fill="{hair}"/><path d="M84,236 C118,220 132,250 122,290 C112,326 84,320 80,300 Z" fill="{sk}" stroke="{K}" stroke-width="6"/>'); return s
def escolta():
    r=random.Random(3); o=G('a','#0f2348','#27517f','#c9655f')+R(0,0,W,H,'url(#a)')
    for x,w,h in((380,170,430),(540,120,560),(1290,140,540),(1420,230,440),(660,90,420),(1200,90,400)): o+=R(x,H-h-90,w,h+100,'#152b52')+''.join(R(x+14+26*i,H-h-60+44*k,13,22,'#ffcf6a') for i in range(int((w-20)/26)) for k in range(int(h/44)) if r.random()<.45)
    o+=poly([(700,1024),(1330,1024),(1080,820),(960,820)],'#0c1a36')+''.join(f'<ellipse cx="{r.uniform(780,1260):.0f}" cy="{r.uniform(900,1010):.0f}" rx="{r.uniform(20,60):.0f}" ry="4" fill="#e9a06a" opacity=".7"/>' for _ in range(16))
    o+=''.join(f'<path d="M{x},{y} l-22,96" stroke="#a9c6e6" stroke-width="4" opacity=".55"/>' for x,y in((r.uniform(300,1750),r.uniform(-60,980)) for _ in range(120)))
    return o+f'<g transform="translate(20 100) scale(1.22)">{mukha("#d99a72","#ff9d8a","#1a1016",1)}</g><g transform="translate(2028 100) scale(-1.22 1.22)">{mukha("#b0744c","#ffb27a","#100d10",0)}</g>'
B['tagulan']=(escolta(),
 T('VILMA ROSA AMIHAN','1024','90',70,'bebas-neue','#ffe27a','#101a3a',10)+T('RICO MADRIGALEJO','1024','160',70,'bebas-neue','#ffe27a','#101a3a',10)+F('Tag-ulan',1024,430,980,'lobster','#fff','#c2185b',26,'#101a3a',16,rot=-4,mx=270)+F('SA ESCOLTA',1024,590,900,'alfa-slab-one','#ffd23a','#101a3a',18,'#101a3a',10)
 +T('“Hanggang kailan ka','1024','690',58,'kaushan-script','#fff','#101a3a',10)+T('maghihintay sa sinehan?”','1024','755',58,'kaushan-script','#fff','#101a3a',10)+R(690,800,668,84,'#c2185b',-2)+T('NGAYONG AGOSTO 14 NA!','1024','863',62,'anton','#fff',rot=-2)+T('LUALHATI B. MARAMOT • TALA PICTURES','1024','965',38,'oswald','#fff','#0c1a36',10))

# 4 BALETE: the tree fills the board, the title drips along the bottom
B['balete']=(G('a','#071a1c','#1f5a44','#9dbb45')+R(0,0,W,H,'url(#a)')+'<circle cx="1024" cy="330" r="265" fill="#f3efb0"/><g transform="translate(1024 760) scale(1.32 .98) translate(-620 -860)">'+balete(620,860,5)+'</g>'+R(0,800,W,224,'#070b0d')
 +'<g transform="translate(120 -180) scale(1.75 1.3)"><path d="M905,790 C880,760 905,640 930,600 C915,560 960,540 975,580 C1000,640 1030,740 1010,790 Z" fill="#eef2e2"/><path d="M925,600 C905,550 985,530 985,600 L1000,720 L960,620 L925,720 Z" fill="#070b0d"/></g>',
 T('HUWAG KANG','255','95',86,'creepster','#f3efb0','#071a1c',12)+T('LILINGON...','255','180',86,'creepster','#f3efb0','#071a1c',12)+T('MARICAR DAPITHAPON','1770','80',46,'oswald','#fff','#071a1c',12)+T('JOJO AGIMAT','1770','138',46,'oswald','#fff','#071a1c',12)+T('at TINTIN MUNTINLUPA','1770','196',46,'oswald','#fff','#071a1c',12)
 +F('BALETE',790,890,1420,'creepster','#d9130f','#070b0d',30,'#070b0d',14,mx=470,sx=1.3)+T('SA IKA-13 KANTO','420','988',88,'creepster','#f3efb0','#070b0d',12)+T('HATINGGABI NG NOB. 1','1130','985',64,'anton','#ff3a2a','#070b0d',10,ls=3)+T('LAGIM FILMS','1905','930',40,'oswald','#f3efb0','#070b0d',10)+T('PENDONG PANGIL','1905','982',34,'oswald','#f3efb0','#070b0d',10))

# 5 TATLONG ITLOG: title is the lid, three heads frying in the pan
def kawali():
    o=rays(1024,760,'#ffd91f','#ff9d1c',22)+ink('M1650,860 L2060,770 V860 L1660,930 Z','#24211f',8)+f'<ellipse cx="1024" cy="800" rx="700" ry="250" fill="#24211f"/><ellipse cx="1024" cy="775" rx="640" ry="200" fill="#4a4440"/>'
    for x,y,w in((560,690,250),(1024,730,290),(1490,690,250)): o+=ink(f'M{x-w},{y+20} C{x-w-20},{y-60} {x-w*.4:.0f},{y-90} {x},{y-70} C{x+w*.5:.0f},{y-100} {x+w+10},{y-40} {x+w-10},{y+30} C{x+w-40},{y+110} {x+30},{y+100} {x},{y+90} C{x-90},{y+130} {x-w+30},{y+90} {x-w},{y+20} Z','#fffdf2',8)
    return o+ulo(560,590,1.02,'#ffc02a',K,'cap',1)+ulo(1490,590,1.02,'#ffc02a',K,'kalbo',-1)+ulo(1024,600,1.28,'#ffb01c',K,'bigote')+'<path d="M324,800 C360,1100 1690,1100 1724,800 C1640,980 1400,1024 1024,1024 C640,1024 400,980 324,800 Z" fill="#24211f"/>'+''.join(f'<path d="M{x},{y} q-14,-26 0,-46 q14,-24 0,-46" stroke="#fff" stroke-width="10" fill="none" opacity=".8" stroke-linecap="round"/>' for x,y in((300,640),(360,560),(790,540),(1270,540),(1720,620)))
B['itlog']=(kawali(),
 F('TATLONG ITLOG',1024,215,1880,'chango','#e2231a','#fff',28,'#5a0d08',18,mx=230)+T('isang kawali!','1024','990',112,'lobster','#fff',K,18)+T('DODONG','170','340',72,'passion-one','#1b4fc0','#fff',10)+T('PALABOK','170','405',72,'passion-one','#1b4fc0','#fff',10)+T('BENTOT','1850','340',72,'passion-one','#1b4fc0','#fff',10)+T('KALAMANSI','1850','405',72,'passion-one','#1b4fc0','#fff',10)
 +star(205,870,165,130,14,'#e2231a',0)+T('PASKO','205','865',88,'bangers','#fff',rot=-8)+T('NA!','205','945',92,'bangers','#fff',rot=-8)+T('at BABALU','1850','905',72,'passion-one','#1b4fc0','#fff',10)+T('BABAERO','1850','970',72,'passion-one','#1b4fc0','#fff',10))

# 6 DAMBUHALA: we are inside the bite
def bunganga():
    o=G('a','#31104c','#b02a5a','#ff9a2e')+R(0,0,W,H,'url(#a)')+''.join(R(x,y,w,600-y,'#2a1038') for x,y,w in((0,400,70),(80,330,60),(150,440,80)))+R(0,600,500,424,'#1d4a5c')
    o+='<path d="M2048,330 L150,250 C240,420 240,640 160,800 L2048,760 Z" fill="#4d0c18"/><path d="M2048,700 C1500,600 900,680 420,790 L2048,800 Z" fill="#c23a52"/><path d="M2048,330 C1700,420 1650,640 2048,720 Z" fill="#1d040a"/>'
    tooth=lambda x,y,w,h:ink(f'M{x-w},{y} Q{x-w*.2:.0f},{y+h*.55:.0f} {x},{y+h} Q{x+w*.3:.0f},{y+h*.5:.0f} {x+w},{y} Z','#fff6d6',8)
    o+=''.join(tooth(x,250+(x-150)*.036,34+(i%3)*8,86+(i%3)*34) for i,x in enumerate(range(215,2010,104)))+''.join(tooth(x,812-(x-150)*.012,32+(i%2)*9,-(72+(i%3)*24)) for i,x in enumerate(range(240,2010,112)))
    o+=ink('M2060,350 L200,290 C90,285 40,220 90,160 C140,90 300,100 420,96 C900,80 1300,60 1480,-20 H2060 Z','#3c7a34',10)+ink('M2060,780 L240,812 C150,820 110,880 170,930 C260,980 700,1000 1100,1040 H2060 Z','#58a045',10)
    o+='<ellipse cx="190" cy="165" rx="34" ry="20" fill="#17301a"/>'+ink('M1500,110 C1560,-10 1800,-10 1850,110 C1780,190 1580,190 1500,110 Z','#ffe21f',12)+'<ellipse cx="1676" cy="90" rx="22" ry="82" fill="#111"/>'+''.join(f'<path d="M{x},{y} q26,-22 52,0" stroke="#234d20" stroke-width="8" fill="none"/>' for x,y in((520,180),(1920,120),(1950,200),(1380,150),(1800,250),(360,190)))
    return o+'<g transform="translate(250 560) rotate(-28) scale(.42)">'+jeep(0,0,1)+'</g>'
B['dambuhala']=(bunganga(),
 F('DAMBUHALA',1085,535,1130,'bowlby-one','#ffe21f','#c2140f',26,'#25081a',16,mx=240)+T('NG ILOG PASIG','1085','645',88,'anton','#fff','#25081a',14,ls=8)+T('NAGISING. NAGUTOM. NAGALIT.','840','180',92,'bebas-neue','#ffe21f','#10180c',20,ls=6,rot=1)+T('RAMON TAGA-ILOG  •  LIGAYA MANDALUYONG  •  DR. EXEQUIEL BUWAYAN','880','925',42,'oswald','#fff','#10180c',16)+T('Direksyon: ISHMAEL TILAPIA','880','985',42,'oswald','#fff','#10180c',16)+T('HUNYO 12','1790','965',96,'anton','#c2140f','#fff',12))

# 7 DIWATA: a komiks page
def komiks():
    A=[(24,24),(690,24),(600,1000),(24,1000)]; Bp=[(728,24),(2024,24),(2024,560),(678,560)]; C=[(674,596),(1420,596),(1370,1000),(636,1000)]; D=[(1458,596),(2024,596),(2024,1000),(1408,1000)]
    cl=''.join(f'<clipPath id="{n}">{poly(p,"#000")}</clipPath>' for n,p in zip('pqrs',(A,Bp,C,D)))
    dot=lambda x0,y0,x1,y1,c:''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="{c}"/>' for x in range(x0,x1,30) for y in range(y0,y1,30))
    o='<defs>'+cl+'</defs>'+R(0,0,W,H,'#f2ead2')
    h='#d99a6c'; her=dot(30,30,700,1000,'#e88a2a')+f'<g transform="translate(330 470) scale(1.35)">'+ink('M-120,-60 C-170,-300 170,-300 120,-60 C150,120 190,260 240,420 H-240 C-190,260 -150,120 -120,-60 Z','#17110f')+ink('M-190,420 C-180,230 -110,200 -44,170 H44 C110,200 180,230 190,420 Z',h)+ink('M-190,420 C-180,300 -150,220 -96,186 L150,330 L190,420 Z','#1f7a5c')+''.join(f'<path d="M{-168+k*46},{250+k*28} l-22,150" stroke="{c}" stroke-width="12"/>' for k,c in zip(range(6),('#ffd21f','#f4efe0')*3))+ink('M-110,215 Q0,300 110,215 L96,196 Q0,262 -96,196 Z','#ffd21f',7)+ink('M-36,80 H36 V180 Q0,215 -36,180 Z','#b97848',7)+ink('M-86,-60 C-90,-170 90,-170 86,-60 C90,40 40,122 0,122 C-40,122 -90,40 -86,-60 Z',h)+'<path d="M40,-130 C104,-90 84,60 4,120 C50,50 64,-40 40,-130 Z" fill="#a8683f"/>'
    her+=''.join(f'<path d="M{d*18},-22 Q{d*42},-52 {d*70},-24 Q{d*42},-8 {d*18},-22 Z" fill="#fff" stroke="{K}" stroke-width="7"/><circle cx="{d*42}" cy="-26" r="11"/>'+ink(f'M{d*12},-58 Q{d*46},-82 {d*78},-60','none',10) for d in(1,-1))+ink('M-6,-10 L-12,26 Q0,36 12,26','none',6)+ink('M-28,62 Q-10,50 0,56 Q10,50 28,62 Q0,86 -28,62 Z','#b3202a',6)+''.join(ink(f'M{x-24},-112 C{x-52},-170 {x-8},-190 {x+t},{-200-h} C{x+16},-190 {x+46},-160 {x+24},-112 Z',c,7) for x,t,h,c in((-84,-26,20,'#ff5a1f'),(84,26,20,'#ff5a1f'),(-44,-10,56,'#ff8a1f'),(44,10,56,'#ff8a1f'),(0,8,92,'#ffc21f')))+ink('M-108,-92 Q0,-146 108,-92 L104,-118 Q0,-172 -104,-118 Z','#7a4a24',7)+'</g>'+ink('M560,1010 L622,120 L640,120 L588,1010 Z','#8a5a2a',7)+ink('M600,130 L640,10 L668,136 Z','#dfe8ee',8)
    vol=rays(1500,300,'#ff9a1f','#ffc83a',20)
    run=R(600,580,900,440,'#ff6a2a')+'<path d="M700,1010 L930,690 H1080 L1330,1010 Z" fill="#4a2034"/><path d="M930,690 H1080 L1060,790 L1020,720 L990,860 L960,730 L945,770 Z" fill="#ffd21f"/>'+star(1005,660,110,60,9,'#ffd21f',7)+R(600,930,900,100,'#2a1420')
    for i,x in enumerate((720,850,1090,1210,1310)): run+=f'<g transform="translate({x} {930+i%2*14}) scale(1.15)" stroke="#120a0e" stroke-width="13" stroke-linecap="round" fill="none"><circle cx="0" cy="-62" r="11" fill="#120a0e"/><path d="M0,-46 L-6,-8 M0,-38 L26,-62 M0,-38 L-26,-58 M-6,-8 L18,14 L10,36 M-6,-8 L-30,8 L-46,-2"/></g>'
    if os.path.exists(HERE+'/meshy/dA.png'):
        im=lambda n,x,y,w,h:f'<image href="file://{HERE}/meshy/{n}.png" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>'; her=im('dA',20,20,676,984); vol=im('dB',674,20,1356,544); run=im('dC',632,592,792,412)
    for n,p,f,art in(('p',A,'#ffb347',her),('q',Bp,'#ffb52a',vol),('r',C,'#ff6a2a',run),('s',D,'#1b8fb0','')): o+=f'<g clip-path="url(#{n})">{poly(p,f)}{art}</g>'+poly(p,'none',14)
    cap=lambda x,y,w,h:ink(f'M{x},{y} h{w} v{h} h{-w} Z','#fff6c8',7)
    return o+cap(740,40,700,62)+cap(700,566,420,58)
B['diwata']=(komiks(),
 T('Mula sa sikat na komiks ng bayan!','1090','87',46,'passion-one',K,j=.3)+F('DIWATA',1360,325,1180,'racing-sans-one','#ffe03a','#b0140e',28,'#06203c',20,rot=-3,mx=290,ls=2)+T('NG','860','490',96,'anton','#fff','#06203c',14)+F('BULKAN',1470,515,980,'racing-sans-one','#ff3a1c','#fff',24,'#06203c',16,rot=-3,mx=200)
 +T('Takbo, bayan, TAKBO!','910','609',46,'passion-one',K,j=.3)+T('AURORA','1720','700',98,'bebas-neue','#ffe03a','#06203c',12)+T('TALISAY','1720','788',98,'bebas-neue','#ffe03a','#06203c',12)+T('LEON BAGWIS • PEPITO UNGGOY','1715','850',36,'oswald','#fff')+R(1470,872,530,64,'#b0140e')+T('MAYO 1 SA LAHAT NG SINEHAN','1735','920',46,'passion-one','#fff')+T('BATHALA PRODUCTIONS','1720','976',32,'bowlby-one','#fff')
 +star(1424,668,104,74,11,'#ffe03a',9)+T('BRRUUM!','1424','684',45,'bangers','#e2231a',rot=-10))

# 8 IRON VERDICT: extreme close-up, no figure at all
def bakal():
    o=G('a','#6d7c8e','#3c4858','#141a24')+R(0,0,W,H,'url(#a)')+poly([(0,0),(2048,0),(2048,70),(1100,150),(948,150),(0,70)],'#8d9cad',10)+poly([(0,330),(900,400),(960,520),(1088,520),(1148,400),(2048,330),(2048,1024),(0,1024)],'#2b3644',10)
    o+=poly([(-20,110),(930,190),(1118,190),(2068,110),(2068,290),(1130,360),(918,360),(-20,290)],'#070a10',14)+poly([(-20,175),(930,238),(1118,238),(2068,175),(2068,235),(1118,310),(930,310),(-20,235)],'#ff2418')+poly([(-20,198),(930,262),(1118,262),(2068,198),(2068,212),(1118,286),(930,286),(-20,212)],'#ffd9c0')
    o+=''.join(f'<circle cx="{x}" cy="{y}" r="17" fill="#a9b6c4" stroke="{K}" stroke-width="6"/>' for x,y in((60,42),(500,86),(1548,86),(1988,42),(70,400),(520,436),(1528,436),(1978,400)))+'<path d="M1500,340 L1590,470 L1570,560 M1590,470 L1660,500" stroke="#0a0e14" stroke-width="9" fill="none"/>'
    return o
B['verdict']=(bakal(),
 T('BRICK STALLARD','470','510',92,'bebas-neue','#fff',K,14,ls=8)+T('OPENS JULY 9','1590','510',92,'bebas-neue','#ffd21f',K,14,ls=8)+F('IRON VERDICT 2',1024,815,1900,'league-gothic','#fff',K,18,K,18,ls=3,sx=1.25,mx=380)
 +R(-10,850,2068,86,'#e2231a')+T('THE  MACHINE  APPEALS','1024','920',72,'anton','#fff',ls=22)+T('DISTRIBUTED BY COLOSSUS PICTURES','1024','992',46,'bebas-neue','#fff',K,10,ls=10))

# 9 KAMAO: fist at the viewer, slanted title, stacked strip like the old Hong Kong bills
def suntok():
    o=rays(1330,560,'#d8201a','#ef5a1e',22)+star(1330,560,470,330,15,'#ffe21f',12)+ulo(1330,255,1.15,'#dca06c','#0f0c0c','pusod')
    sk,sd='#e0a672','#a8683f'; o+=ink('M1130,470 C1090,560 1100,760 1180,830 H1500 C1580,760 1580,560 1530,470 Z',sd,12)
    for i,x in enumerate((1105,1222,1340,1458)): o+=ink(f'M{x},{470-(18 if i in(1,2) else 0)} q0,-62 58,-62 q58,0 58,62 V640 q0,42 -58,42 q-58,0 -58,-42 Z',sk,11)+f'<path d="M{x+20},{470-(18 if i in(1,2) else 0)} q4,-34 34,-38" stroke="#fbd9ae" stroke-width="13" fill="none" stroke-linecap="round"/>'
    o+=ink('M1090,640 C1130,600 1200,640 1290,660 C1400,680 1440,700 1420,750 C1390,800 1260,790 1180,770 C1110,750 1060,690 1090,640 Z',sk,11)
    o+=''.join(ink(f'M{a},{b} L{c},{d}','none',12) for a,b,c,d in((1010,330,950,280),(1640,330,1690,290),(990,820,930,880)))
    return o+R(1836,0,212,1024,'#f4c51c')+R(1828,0,10,1024,K)+ink('M120,850 H560 C540,960 460,1010 340,1010 C220,1010 140,960 120,850 Z','#fff',10)+'<path d="M150,892 H532" stroke="#1b4fc0" stroke-width="16"/>'+ink('M150,850 C190,800 240,840 280,806 C330,836 370,800 410,830 C450,806 500,820 530,850 Z','#ffe08a',8)+ink('M430,840 L600,640 M470,846 L650,670','none',14,'#8a4b24')
B['kamao']=(suntok(),
 R(1836,-60,212,1150,'#f4c51c')+R(1828,-60,10,1150,K)+ F('KAMAO',535,400,930,'bangers','#ffe21f',K,30,'#7a0c08',24,rot=-12,mx=400)+F('NG MAMI MASTER',545,585,860,'bangers','#fff',K,20,K,10,rot=-12)+T('LIM TEK SAN','255','160',88,'bebas-neue','#ffe21f',K,12,rot=-12)
 +''.join(T(c,'1942',str(112+i*104),100,'bowlby-one','#b3140f') for i,c in enumerate('HONG'))+''.join(T(c,'1942',str(560+i*104),100,'bowlby-one',K) for i,c in enumerate('KONG'))+R(640,905,1188,119,K)+T('Isang mangkok. Sandaang kaaway.','1235','956',48,'kaushan-script','#fff')+T('DOBLE PROGRAMA • P35 LANG • GINTONG DRAGON FILMS','1235','1008',38,'anton','#ffe21f',ls=1))

# 10 LETTERING ONLY: one wide sheet over a narrow one
B['letra']=(R(0,0,1330,H,'#dfe4ee')+R(1342,0,706,H,'#dbe8d6')+R(1330,0,12,H,'#1a1a1a')+pencil(0,1330)+pencil(1342,2048),
 F('BISTADO',660,370,1180,'passion-one','#d9252b',K,14,K,24,rot=-2,mx=430)+T('KA NA!','720','760',430,'passion-one','#f08c1e',K,14,K,30,rot=-2)+T('NGAYON SA SINEHANG ITO','665','950',92,'bebas-neue',K,ls=10)
 +''.join(F(t,1695,y,600,'passion-one',c,mx=m) for t,y,c,m in(('PUSO',300,'#d32f45',300),('SA',430,K,130),('TRI',660,'#1b4fc0',270),('CYCLE',860,'#1b4fc0',230)))+T('DOBLE PROGRAMA','1695','960',70,'bebas-neue','#d9252b',ls=4))

# VIOLATORS: every board carries COMING SOON or NOW SHOWING. Separate overlay; override with --soon or --now
def viol(kind,x,y,k,rot,f,c,words,edge=K):
    a,b=words; sh='#000" opacity=".35'
    if kind=='burst': g=star(12,16,172,132,16,sh,0)+star(0,0,172,132,16,f,9)+F(a,0,-6,215,'bangers',c,mx=92)+F(b,0,74,225,'bangers',c,mx=92)
    if kind=='seal': g=f'<circle cx="10" cy="14" r="150" fill="{sh}"/><circle r="150" fill="{f}" stroke="{edge}" stroke-width="9"/><circle r="128" fill="none" stroke="{c}" stroke-width="7"/>'+F(a,0,-8,205,'passion-one',c,mx=90)+F(b,0,66,205,'passion-one',c,mx=90)
    if kind=='plaque': g=f'<g transform="translate(10 14)">{poly([(-235,-62),(240,-74),(232,66),(-242,60)],sh)}</g>'+poly([(-235,-62),(240,-74),(232,66),(-242,60)],f,9)+F(a+' '+b,0,29,420,'anton',c,mx=84)
    if kind=='sash': g=R(-420,-58,840,130,sh)+R(-420,-66,840,130,f)+R(-420,-54,840,7,c)+R(-420,46,840,7,c)+F(a+' '+b,0,29,400,'anton',c,mx=82)
    if kind=='arrow': g=f'<g transform="translate(10 14)">{poly([(-230,-84),(130,-84),(130,-130),(260,0),(130,130),(130,84),(-230,84)],sh)}</g>'+poly([(-230,-84),(130,-84),(130,-130),(260,0),(130,130),(130,84),(-230,84)],f,9)+F(a,-30,-8,320,'passion-one',c,mx=84)+F(b,-30,64,320,'passion-one',c,mx=84)
    if kind=='snipe': g=f'<g transform="translate(8 10)">{poly([(-250,-50),(-130,-58),(20,-50),(250,-60),(244,52),(60,46),(-110,56),(-246,48)],sh)}</g>'+poly([(-250,-50),(-130,-58),(20,-50),(250,-60),(244,52),(60,46),(-110,56),(-246,48)],f)+F(a+' '+b,0,30,440,'alfa-slab-one',c,mx=84)
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({k})">{g}</g>'
SOON,NOW=('COMING','SOON!'),('NOW','SHOWING!')
V={ # shape, x, y, scale, tilt, fill, lettering, wording
 'boy':('burst',1858,738,1.08,-10,'#d3302a','#fff',NOW), 'ligaya':('seal',1815,200,1.2,10,'#ffe03a','#c2185b',SOON), 'sweldo':('sash',1840,212,1.0,45,'#ffd21f','#b3140f',NOW),
 'tagulan':('burst',225,810,1.22,-12,'#ffd23a','#b0124a',SOON), 'balete':('seal',1893,420,.98,12,'#d9130f','#f3efb0',SOON), 'itlog':('arrow',1775,625,1.0,-8,'#1b4fc0','#fff',SOON),
 'dambuhala':('burst',1868,705,1.05,10,'#fff6d6','#c2140f',SOON), 'diwata':('plaque',300,890,1.12,-7,'#e2231a','#ffe03a',SOON), 'verdict':('snipe',1650,215,1.4,5,'#ffd21f','#14100f',SOON),
 'kamao':('seal',165,850,.98,-12,'#1b4fc0','#ffe21f',NOW), 'letra':('burst',1292,898,.98,-12,'#ffd21f','#d3302a',NOW)}
for _k,(_s,_x,_y,_q,_r,_f,_c,_w) in V.items():
    _w=SOON if '--soon' in sys.argv else NOW if '--now' in sys.argv else _w; B[_k]=(B[_k][0],B[_k][1]+viol(_s,_x,_y,_q,_r,_f,_c,_w))
JS="""document.querySelectorAll('text[data-j]').forEach(t=>{const j=+t.dataset.j,s=t.textContent,f=+t.getAttribute('font-size');let h=7;for(const c of s)h=(h*31+c.charCodeAt(0))>>>0;
const r=()=>{h=(h*1664525+1013904223)>>>0;return h/4294967296-.5};const n=[...s].length;let prev=0,d=[],rot=[];for(let i=0;i<n;i++){const y=r()*f*.035*j;d.push((y-prev).toFixed(2));prev=y;rot.push((r()*2.6*j).toFixed(2))}t.setAttribute('dy',d.join(' '));t.setAttribute('rotate',rot.join(' '))})"""
def noise(h,w,cx,cy,seed):
    n=np.random.default_rng(seed).normal(size=(max(2,int(h/cy)+2),max(2,int(w/cx)+2))).astype(np.float32); return cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC)
def paint(im,seed,painted=False):
    """Brush work, plywood sheets, sun and rain."""
    h,w=im.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    im=cv2.remap(im,xx+noise(h,w,46,46,seed)*1.15,yy+noise(h,w,46,46,seed+1)*1.15,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    im=(im if painted else cv2.xphoto.oilPainting(im,2,1)).astype(np.float32)   # real painted art keeps its own strokes
    s=noise(h,w,34,2.2,seed+2)*.5+noise(h,w,3,26,seed+3)*.35+noise(h,w,2,2,seed+4)*.25; im*=(1+.045*s)[...,None]
    im*=(1+.05*noise(h,w,260,200,seed+5))[...,None]                                          # patchy mixes
    r=np.random.default_rng(seed+6); x=0.                                                    # canvas sheet: vertical folds, one sewn seam
    while x<w:
        x+=r.uniform(90,230); c=x+noise(h,1,1,400,int(x)+seed)[:,:1]*5; d=xx-c; a=r.uniform(.05,.13)
        im*=(1+a*(np.exp(-((d+5)/6)**2)-1.15*np.exp(-((d-5)/7)**2)))[...,None]
    im[h//2:h//2+2]*=.86; im[h//2+2:h//2+4]*=1.05
    st=np.clip(noise(h,w,14,900,seed+7)-.9,0,2)*np.clip(1-yy/h*1.15,0,1); im=im*(1-.16*st[...,None])+np.array([70,84,92],np.float32)*(.10*st[...,None])
    im=(im/255)**.94*255; g=im.mean(2,keepdims=True); im=g+(im-g)*.93; im=im*.93+np.array([12,16,17],np.float32)
    e=np.minimum.reduce([xx,yy,w-xx,h-yy]); im*=(.80+.20*np.clip(e/14,0,1))[...,None]
    return im.clip(0,255).astype(np.uint8)
FIT=lambda x:f'<g transform="translate(0 512) scale(1 .94) translate(0 -512)">{x}</g>'   # CS2 shows 2.13:1, so keep the layout inside the middle 94 %
def html(k,guide=False):
    bg,tx=B[k]; fit=(lambda x:x) if k=='sweldo' else FIT; art=None if guide else next((p for p in(f'{HERE}/art/{k}.png',f'{HERE}/art/{k}.jpg') if os.path.exists(p)),None)
    if art: bg=f'<image href="file://{art}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>'
    elif guide: import re; bg=re.sub(r'<path d="[^"]*" stroke="[^"]*" stroke-width="1.6" fill="none" opacity=".42"/>','',bg)
    else: bg=bg+fit(bg)
    css=''.join(f"@font-face{{font-family:'{n}';src:url(file://{f})}}" for n,f in FONT.items())
    return f'<meta charset=utf-8><style>{css}body{{margin:0}}svg{{display:block}}</style><svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{BRUSH}{bg}{"" if guide else fit(tx)}</svg><script>{JS}</script>'
GUIDE='--guide' in sys.argv   # art only, 16:9, to hand to the painter
if __name__=='__main__':
    from playwright.sync_api import sync_playwright
    ids=[a for a in sys.argv[1:] if a in B] or list(B); os.makedirs(HERE+'/pictures',exist_ok=True)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=os.environ.get('CHROME') or None); pg=b.new_page(viewport=dict(width=W,height=H))
        for n,k in enumerate(ids):
            f=f'{HERE}/pictures/{k}.html'; open(f,'w').write(html(k,GUIDE)); pg.goto('file://'+f); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(250)
            m=pg.evaluate("[...document.querySelectorAll('text')].map(t=>[t.textContent,t.getBoundingClientRect()]).filter(([s,r])=>r.left<20||r.right>2028||r.top<-60||r.bottom>1060).map(([s,r])=>s+' '+Math.round(r.left)+'..'+Math.round(r.right))")
            if m: print(k,'NEAR EDGE',set(m))
            raw=cv2.imdecode(np.frombuffer(pg.screenshot(),np.uint8),1)
            if GUIDE: os.makedirs(HERE+'/guide',exist_ok=True); cv2.imwrite(f'{HERE}/guide/{k}.png',cv2.copyMakeBorder(raw,64,64,0,0,cv2.BORDER_REPLICATE)); os.remove(f); continue
            cv2.imwrite(f'{HERE}/pictures/{k}.png',paint(raw,list(B).index(k)*50+3,os.path.exists(f'{HERE}/art/{k}.png') or (k=='diwata' and os.path.exists(HERE+'/meshy/dA.png')))[32:992],[cv2.IMWRITE_PNG_COMPRESSION,9]); os.remove(f)
        b.close()
