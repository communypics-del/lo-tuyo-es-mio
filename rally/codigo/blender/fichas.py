"""Fichas de los autos. t = metros desde la trompa hacia atras; z = alto. Todo en metros reales. Nombres y logos inventados."""
C={}
def auto(id,**k):C[id]=k
# cen: silueta por el medio. cow: base del parabrisas; fr/rr: principio y fin del techo; bas: base de la luneta. cin: linea de cintura. gua: cuanto sobresale el guardabarro sobre el capo
# tec: medio ancho del techo. fl: ensanche natural de los guardabarros (adelante, atras). pil: parantes (t). pu: puerta (t0,t1). plan: curva de trompa y cola vista de arriba
auto('vinchuca',src='T930',bur=0,saca=[(-.28,.28,-2.2,-1.75,.60,.80)],cab=(.72,-1.42),cin=.82,ala=(-1.34,.72),alt=.2,tapa=(-1.40,-1.985,.50),pu=(1.45,2.55),ala2='gt',foc=[],cg=.45)
auto('torcaza',src='RX7',bur=0,arco=1.10,ensr=.5,kit=.045,cab=(.75,-1.4),cin=.83,ala=(-1.6,.88),pu=(1.45,2.60),ala2='gt',foc=[(.655,.335,.036),(.535,.325,.034)],tun=1)
auto('bolita',L=3.05,W=1.40,cg=.47,ej=(.56,2.40),R=.268,cen=[(0,.56),(.02,.64),(.06,.70),(.14,.745),(.30,.785),(.50,.815),(.74,.85),(.82,.91),(1.0,1.10),(1.13,1.235),(1.28,1.30),(1.6,1.335),(1.95,1.315),(2.15,1.265),(2.36,1.11),(2.54,.955),(2.64,.885),(2.80,.83),(2.93,.76),(3.01,.68),(3.05,.58)],
 cow=.78,fr=1.17,rr=2.10,bas=2.57,cin=[(.7,.84),(1.2,.855),(2.0,.86),(2.5,.86),(2.7,.83)],gua=[(0,0),(.35,.022),(.8,.0),(3.05,0)],tec=.47,fl=(.025,.03),pil=[(1.76,1.84)],lat=(.88,2.30),pu=(.80,1.76),plan=(.11,.10),frente=(-.03,-.02),
 luz=('ojo',.455,.60,.092),cola=('parado',.52,.585),rej=[],tomas=[],ale='gt',par=1,persianas=[(2.66,2.92,.34)],esc=[-.30],cap=(.14,.70,.42),bau=(2.64,2.99,.42),pf=.40,pt=.42,kit=.05,cromos=1)
auto('yaguar',esp=(.722,.34,.66,.862),src='TC6',suelo=-.74,eje=(1.17,-1.32),R=.32,cab=(.80,-1.5),cin=.9,ala=(-1.6,1.0),pu=(1.40,2.62),ala2='gt',foc=[(.655,.655,.05),(.425,.665,.038)])
auto('centella',espm=.13,src='NSX',borra=[(-.32,.32,.715,.79,'t',(.75,.16,.05)),(-.08,.08,.45,.66,'f',None)],suelo=-.04,eje=(1.20,-1.38),R=.325,cab=(.9,-1.1),cin=.82,arco=1.13,pu=(1.45,2.55),ala2='gt',foc=[],cg=.53)
auto('arana',singoma=1,src='YG',suelo=-.86,eje=(1.16,-1.29),R=.335,cab=(1.0,-1.0),cin=.80,rr=2.55,bas=3.40,ala=(-1.65,.89),alt=.10,pu=(1.42,2.62),ala2='gt',foc=[],cg=.55)
auto('puma',src='TL2',arco=1.13,suelo=-.70,eje=(1.20,-1.20),R=.315,esc=(.97,.90,1.0),cab=(.80,-1.75),cin=.88,pu=(1.35,2.45),foc=[],ala2='alto',kit=.045,cg=.50,borra=[(-.3,.3,.38,.75,'t',None)])
auto('chamame',src='IMP',cab=(.8,-1.6),cin=.85,ala=(-1.5,.92),pu=(1.22,2.62),ala2='gt',foc=[(.60,.575,.045),(.47,.575,.040)],tun=1,limp=1,pf=.40)
auto('benteveo',src='SX',cabr=(1.15,-1.4),suelo=-.62,eje=(1.30,-1.26),R=.33,cab=(.85,-1.4),cin=.92,ala=(-1.6,1.02),pu=(1.42,2.55),ala2='alto',foc=[])
# hatch de rally: mismas carrocerias libres con otras proporciones
H_=dict(src='HI',cabr=(1.25,-1.5),suelo=-.57,eje=(1.30,-1.26),R=.33,cab=(.9,-1.5),cin=1.0,pu=(1.20,2.40),cg=.55)
auto('sky34',esp=(.742,.42,.73,.925),src='SKY',cab=(.97,-1.5),cin=.90,ala=(-1.5,.98),pu=(1.65,2.95),ala2='gt',foc=[(.66,.64,.055),(.50,.64,.045)],tun=1,limp=1,cg=.52)

def polo(x,y,z):
    # trompa mas llena y vertical, techo que cae menos atras
    t=max(0,min(1,(y-1.35)/.6));z=z+.05*t*max(0,min(1,(z-.5)/.35));y=y+(.07*t if z>.55 else 0)
    if y<-.3 and z>1.05:z+=.05*min(1,(-.3-y)/.8)
    return x,y,z
def citro(x,y,z):
    # cabina mas alta y corta, hombros marcados
    if z>.95:z=.95+(z-.95)*1.09;x*=.985
    if y>1.45:y-=.12*min(1,(y-1.45)/.5)
    return x,y,z
def yari(x,y,z):
    # trompa corta y baja, cola cortada
    t=max(0,min(1,(y-1.4)/.55));z-=.045*t*(z>.5);y-=.10*t
    if y<-1.5:y+=.10*min(1,(-1.5-y)/.4)
    return x,y,z
def coreano(x,y,z):
    # mas largo y chato, techo mas bajo
    if z>.98:z=.98+(z-.98)*.93
    if y>1.6 and z>.6:y+=.05
    return x,y,z
CAPO=[(-.9,.9,1.2,1.7,.75,.95)]
auto('zorro',src='ES',arco=1.13,suelo=-.61,eje=(1.365,-1.265),R=.33,cab=(.95,-1.55),cin=.98,ala=(-1.75,1.08),pu=(1.38,2.30),ala2='alto',foc=[(.565,.585,.043)],cg=.55)

# ---------- los emblematicos (version 34). src '@x' = carroceria preparada por cuerpos.py
def E_(id,x,L,cow,bas,cin,p0,p1,**k):
    d=dict(src='@'+x,cab=(cow,bas),cin=cin,pu=(L/2-p0,L/2-p1),ala2='alto',arco=1.12,kit=.05,cg=.52,foc=[]);d.update(k);auto(id,**d)
E_('grillo','mini',3.05,.70,-1.35,.88,.60,-.36,kit=.05,R=.262,ala2='gt',cg=.60)
E_('torito','f131',4.18,.86,-1.5,.88,.78,-.45,ala2='gt',kit=.07)
E_('galgo','escort2',3.98,.78,-1.5,.88,.70,-.33,ala2='pato',kit=.07,cg=.50)
E_('condor','quattro',4.16,.70,-1.7,.88,.58,-.40,ala2='gt',kit=.09)
E_('yarara','p205',3.82,.95,-1.75,.86,.72,-.52,esc=(1.02,1.03,1.0),kit=.08,ala2='gt',ale='alto',cg=.45)
E_('chimango','s4',4.0,.88,-1.85,.91,.70,-.28,kit=.06,ala2='gt',cg=.45)
E_('gavilan','r04',3.90,.85,-1.75,.87,.66,-.35,arco=0,kit=.05,ala=(-1.1,1.27),alt=.1)
E_('aguila','h05',4.21,1.0,-1.8,.90,.80,-.45,arco=0,kit=.05,ala=(-1.25,1.05),alt=.14)
E_('cimarron','evo6',4.35,1.05,-1.75,.97,.84,-.30,arco=0,kit=.05,ala=(-1.70,1.10),alt=.14,ala2='gt')
E_('gatomontes','p206',4.0,1.05,-1.85,1.0,.74,-.60,kit=.06,ala=(-1.25,1.36),alt=.06,ala2='gt')
auto('tatu',esp=(.77,.58,.88,.88),src='FN',suelo=-.72,eje=(1.47,-1.18),R=.33,cab=(.9,-1.5),cin=1.0,pu=(1.25,2.45),ale=None,ala=(-1.75,1.10),ala2='alto',foc=[(.60,.70,.06)],cg=.55)
E_('zorzal','xsara',4.17,1.0,-1.8,.92,.80,-.45,ale='alto',kit=.06,ala2='gt')
E_('cardenal','c4',4.27,1.25,-1.95,.94,.95,-.30,kit=.06,ale='alto',ala2='gt')
E_('liebre','polo',3.98,1.0,-1.85,.98,.80,-.30,kit=.07,ale='gt',ala2='alto')
auto('tucan',**{**H_,'esc':(.98,.99,1.0)},ala=(-1.55,1.20),ale='gt',ala2='alto',kit=.06)
E_('jilguero','yaris',3.995,1.1,-1.85,1.0,.75,-.50,kit=.07,ale='gt',ala2='alto',ala=(-1.2,1.28),alt=.05)
E_('ocelote','puma1',4.15,1.12,-1.95,1.0,.78,-.52,kit=.07,ale='gt',ala2='alto')
E_('chingolo','r18',4.37,.95,-1.6,.89,.78,-.12,ala2='pato',kit=.04)
E_('pampero','r12',4.34,.92,-1.45,.88,.76,-.06,ala2='pato',kit=.04)
E_('quebracho','p504',4.49,.95,-1.52,.93,.80,-.10,ala2='pato',kit=.03)
E_('potrillo','gol',3.93,.92,-1.85,.89,.74,-.45,ala2='gt',kit=.05)
auto('colibri',L=3.85,W=1.55,cg=.43,ej=(.80,2.90),R=.295,cen=[(0,.44),(.02,.51),(.07,.565),(.20,.625),(.45,.69),(.75,.745),(1.0,.785),(1.12,.82),(1.35,.945),(1.60,1.065),(1.85,1.12),(2.05,1.13),(2.3,1.105),(2.65,1.02),(3.0,.915),(3.35,.825),(3.62,.755),(3.78,.68),(3.83,.60),(3.85,.52)],
 cow=1.10,fr=1.62,rr=2.28,bas=2.98,cin=[(.7,.78),(1.2,.80),(2.0,.82),(2.8,.82),(3.4,.76)],gua=[(0,0),(.45,.07),(.8,.085),(1.2,.02),(2.4,.0),(2.9,.05),(3.4,.03),(3.85,0)],tec=.46,fl=(.05,.07),pil=[(1.98,2.06)],lat=(1.24,2.62),pu=(1.18,2.05),plan=(.16,.12),frente=(-.05,-.03),
 luz=('redondo',.52,.585,.088),cola=('redondos',.50,.60),rej=[],tomas=[],ale='pato',ala2='gt',persianas=[(3.02,3.45,.38)],esc=[-.25,.25],cap=(.20,1.0,.42),bau=(3.05,3.75,.45),pf=.42,pt=.42,kit=.05,cromos=1,foc=[(.255,.50,.066)])
auto('halcon',L=3.71,W=1.75,cg=.41,ej=(.80,2.98),R=.315,cen=[(0,.38),(.02,.43),(.08,.47),(.3,.535),(.6,.61),(.85,.68),(1.02,.735),(1.2,.86),(1.45,1.02),(1.62,1.09),(1.8,1.11),(2.05,1.10),(2.2,1.085),(2.45,1.03),(2.8,.965),(3.2,.915),(3.55,.885),(3.67,.83),(3.71,.70)],
 cow=1.0,fr=1.58,rr=2.16,bas=2.62,cin=[(.7,.74),(1.1,.78),(1.8,.82),(2.3,.85),(3.0,.86)],gua=[(0,0),(.4,.05),(.8,.075),(1.15,.01),(2.3,.0),(2.98,.02),(3.71,0)],tec=.44,fl=(.06,.09),pil=[(1.92,2.12)],lat=(1.10,2.14),pu=(1.10,1.98),plan=(.13,.05),frente=(-.08,.03),
 luz=('nada',.6,.55,.1),cola=('redondos',.62,.66),rej=[],tomas=[],ale='pato',ala2='gt',persianas=[(2.66,3.3,.46)],esc=[-.12,.12],cap=(.22,.92,.50),bau=(2.75,3.6,.55),pf=.44,pt=.46,kit=.05,foc=[(.56,.50,.075),(.36,.50,.075)])
