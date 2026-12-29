"""Fichas de los autos. t = metros desde la trompa hacia atras; z = alto. Todo en metros reales. Nombres y logos inventados."""
C={}
def auto(id,**k):C[id]=k
# cen: silueta por el medio. cow: base del parabrisas; fr/rr: principio y fin del techo; bas: base de la luneta. cin: linea de cintura. gua: cuanto sobresale el guardabarro sobre el capo
# tec: medio ancho del techo. fl: ensanche natural de los guardabarros (adelante, atras). pil: parantes (t). pu: puerta (t0,t1). plan: curva de trompa y cola vista de arriba
auto('vinchuca',src='T930',saca=[(-.28,.28,-2.2,-1.75,.60,.80)],cab=(.72,-1.42),cin=.82,ala=(-1.25,.83),pu=(1.45,2.55),ala2='gt',foc=[(.60,.66,.07)],cg=.45)
auto('vinchucak',src='B96',borra=[(-.30,.30,.62,.90,'t',None),(-.12,.12,.45,.80,'f',None)],suelo=-.13,eje=(1.20,-1.19),R=.33,esc=(1.04,1.03,.96),cab=(.75,-1.4),cin=.85,pu=(1.40,2.55),ale='gt',ala2='alto',foc=[(.62,.60,.07)],cg=.45,kit=.05)
auto('torcaza',src='RX7',cab=(.75,-1.4),cin=.83,ala=(-1.5,.94),pu=(1.45,2.60),ala2='gt',foc=[],tun=1)
auto('bolita',L=3.05,W=1.38,cg=.47,ej=(.58,2.42),R=.265,cen=[(0,.68),(.03,.745),(.15,.775),(.45,.805),(.72,.84),(.80,.90),(1.0,1.10),(1.13,1.235),(1.28,1.29),(1.6,1.31),(2.0,1.29),(2.18,1.255),(2.38,1.09),(2.55,.93),(2.63,.87),(2.85,.825),(3.0,.79),(3.05,.73)],
 cow=.76,fr=1.16,rr=2.14,bas=2.58,cin=[(.7,.83),(1.2,.845),(2.0,.85),(2.5,.86),(2.7,.84)],gua=[(0,0),(.4,.004),(3.05,0)],tec=.49,fl=(.015,.02),pil=[(1.76,1.84)],lat=(.86,2.32),pu=(.80,1.76),plan=(.035,.03),frente=(-.02,-.01),
 luz=('cuadro',.50,.60,.085),cola=('parado',.55,.60),rej=[(-.30,.30,.34,.40)],tomas=[],ale='gt',par=1,persianas=[(2.66,2.92,.36)],esc=[-.30],cap=(.12,.70,.44),bau=(2.64,2.99,.44),pf=.44,pt=.45,kit=.10)
auto('yaguar',src='TC6',suelo=-.74,eje=(1.17,-1.32),R=.32,cab=(.80,-1.5),cin=.9,ala=(-1.6,1.0),pu=(1.40,2.62),ala2='gt',foc=[(.66,.66,.075),(.50,.66,.06)])
auto('centella',src='NSX',borra=[(-.32,.32,.715,.79,'t',(.75,.16,.05)),(-.08,.08,.45,.66,'f',None)],suelo=-.04,eje=(1.20,-1.38),R=.325,cab=(.9,-1.1),cin=.82,ala=(-1.6,.86),pu=(1.45,2.55),ala2='gt',foc=[(.60,.55,.05)],cg=.53)
auto('puma',L=3.82,W=1.68,cg=.50,ej=(.70,3.24),R=.32,cen=[(0,.66),(.03,.745),(.2,.785),(.55,.835),(.98,.90),(1.12,.985),(1.42,1.175),(1.62,1.30),(1.85,1.345),(2.3,1.355),(2.9,1.335),(3.15,1.30),(3.35,1.18),(3.6,1.0),(3.70,.93),(3.77,.88),(3.82,.80)],
 cow=1.02,fr=1.64,rr=3.08,bas=3.64,cin=[(.98,.895),(1.7,.915),(2.7,.935),(3.4,.95),(3.7,.92)],gua=[(0,0),(.4,.008),(3.82,0)],tec=.53,fl=(.05,.085),pil=[(2.36,2.44),(3.02,3.10)],lat=(1.16,3.40),pu=(1.10,2.36),plan=(.06,.04),frente=(-.03,-.015),
 luz=('trapecio',.60,.585,.075),cola=('cuadros',.62,.72),rej=[(-.36,.36,.53,.64),(-.44,.44,.29,.39)],tomas=[],ale='techo',ala2='alto',esc=[-.35],capt=1,persianas=[],cap=(.14,.94,.56),bau=(3.40,3.80,.56),pf=.48,pt=.52,latp=1)
auto('chamame',src='IMP',cab=(.8,-1.6),cin=.85,ala=(-1.5,.92),pu=(1.22,2.62),ala2='gt',foc=[(.60,.575,.045),(.47,.575,.040)],tun=1,limp=1,pf=.40)
auto('benteveo',src='SX',suelo=-.62,eje=(1.30,-1.26),R=.33,cab=(.85,-1.4),cin=.92,ala=(-1.6,1.02),pu=(1.42,2.55),ala2='alto',foc=[])
auto('tero',src='FN',suelo=-.72,eje=(1.47,-1.18),R=.33,cab=(.9,-1.5),cin=1.0,pu=(1.25,2.45),ale=None,ala=(-1.75,1.10),ala2='alto',foc=[(.60,.70,.06)],cg=.55)
# hatch de rally: mismas carrocerias libres con otras proporciones
H_=dict(src='HI',suelo=-.57,eje=(1.30,-1.26),R=.33,cab=(.9,-1.5),cin=1.0,pu=(1.20,2.40),cg=.55)
auto('sky34',src='SKY',cab=(.97,-1.5),cin=.90,ala=(-1.5,.98),pu=(1.65,2.95),ala2='gt',foc=[(.66,.64,.055),(.50,.64,.045)],tun=1,limp=1,cg=.52)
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
auto('calandria',**{**H_,'esc':(.925,.965,.965),'def':polo},sacap=CAPO,ala=(-1.45,1.17),ale='alto',ala2='gt',kit=.05,foc=[(.56,.67,.05)],suelta=1)
auto('huron',**{**dict(src='FN',suelo=-.72,eje=(1.47,-1.18),R=.33,cab=(.9,-1.5),cin=.97,pu=(1.25,2.50),cg=.54),'esc':(1.07,1.075,.97),'def':coreano},sacap=[(-.6,.6,-1.8,-1.25,1.2,1.5)],ala=(-1.95,1.12),ale='gt',ala2='alto',kit=.09,foc=[(.60,.68,.06)])
auto('tijereta',**{**H_,'esc':(.94,.985,1.0),'def':citro},ala=(-1.52,1.20),ala2='gt',kit=.07,foc=[(.60,.68,.05)])
auto('carancho',**{**H_,'esc':(.935,.97,.975),'def':yari},ala=(-1.45,1.17),ale='alto',ala2='gt',kit=.08,foc=[(.60,.64,.05)])
auto('zorro',src='ES',suelo=-.61,eje=(1.365,-1.265),R=.33,cab=(.95,-1.55),cin=.98,ala=(-1.75,1.08),pu=(1.38,2.30),ala2='alto',foc=[(.60,.62,.05)],cg=.55)
