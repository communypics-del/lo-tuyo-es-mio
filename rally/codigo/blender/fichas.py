"""Fichas de los autos. t = metros desde la trompa hacia atras; z = alto. Todo en metros reales. Nombres y logos inventados."""
C={}
def auto(id,**k):C[id]=k
# cen: silueta por el medio. cow: base del parabrisas; fr/rr: principio y fin del techo; bas: base de la luneta. cin: linea de cintura. gua: cuanto sobresale el guardabarro sobre el capo
# tec: medio ancho del techo. fl: ensanche natural de los guardabarros (adelante, atras). pil: parantes (t). pu: puerta (t0,t1). plan: curva de trompa y cola vista de arriba
auto('vinchuca',src='T930',bur=0,saca=[(-.28,.28,-2.2,-1.75,.60,.80)],cab=(.72,-1.42),cin=.82,ala=(-1.34,.72),alt=.2,tapa=(-1.40,-1.985,.50),pu=(1.45,2.55),ala2='gt',foc=[],cg=.45)
auto('vinchucak',src='B96',borra=[(-.30,.30,.62,.90,'t',None),(-.12,.12,.45,.80,'f',None)],suelo=-.13,eje=(1.20,-1.19),R=.33,esc=(1.04,1.03,.96),cab=(.75,-1.4),cin=.85,pu=(1.40,2.55),ale='gt',ala2='alto',foc=[],cg=.45,kit=.045)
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
auto('tero',esp=(.77,.58,.88,.88),src='FN',suelo=-.72,eje=(1.47,-1.18),R=.33,cab=(.9,-1.5),cin=1.0,pu=(1.25,2.45),ale=None,ala=(-1.75,1.10),ala2='alto',foc=[(.60,.70,.06)],cg=.55)
# hatch de rally: mismas carrocerias libres con otras proporciones
H_=dict(src='HI',cabr=(1.25,-1.5),suelo=-.57,eje=(1.30,-1.26),R=.33,cab=(.9,-1.5),cin=1.0,pu=(1.20,2.40),cg=.55)
auto('sky34',esp=(.742,.42,.73,.925),src='SKY',cab=(.97,-1.5),cin=.90,ala=(-1.5,.98),pu=(1.65,2.95),ala2='gt',foc=[(.66,.64,.055),(.50,.64,.045)],tun=1,limp=1,cg=.52)
auto('hornero',**{**H_,'esc':(.94,1.,1.)},ala=(-1.55,1.20),ala2='alto')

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
auto('calandria',**{**H_,'esc':(.925,.965,.965),'def':polo},sacap=CAPO,ala=(-1.45,1.17),ala2='gt',kit=.05,foc=[(.56,.67,.05)],suelta=1)
auto('huron',esp=(.82,.58,.92,.865),**{**dict(src='FN',suelo=-.72,eje=(1.47,-1.18),R=.33,cab=(.9,-1.5),cin=.97,pu=(1.25,2.50),cg=.54),'esc':(1.07,1.075,.97),'def':coreano},sacap=[(-.6,.6,-1.8,-1.25,1.2,1.5)],ale='gt',ala=(-1.95,1.12),ala2='alto',kit=.055,foc=[(.60,.68,.06)])
auto('tijereta',**{**H_,'esc':(.94,.985,1.0),'def':citro},ala=(-1.52,1.20),ala2='gt',kit=.05,foc=[(.60,.68,.05)])
auto('carancho',**{**H_,'esc':(.935,.97,.975),'def':yari},ala=(-1.45,1.17),ala2='gt',kit=.05,foc=[(.60,.64,.05)])
auto('zorro',src='ES',arco=1.13,suelo=-.61,eje=(1.365,-1.265),R=.33,cab=(.95,-1.55),cin=.98,ala=(-1.75,1.08),pu=(1.38,2.30),ala2='alto',foc=[(.565,.585,.043)],cg=.55)
