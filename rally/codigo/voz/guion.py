# arma el guion para grabar al copiloto: guion.py hojas.txt salida.txt claves.json
import sys,re,json
H={l[1:].strip() for l in open(sys.argv[1]) if l[0]=='@'};H|={re.sub('izquierda|derecha',lambda m:'derecha' if m[0]=='izquierda' else 'izquierda',t) for t in H}
N=['uno','dos','tres','cuatro','cinco','seis'];H|={f'{l} {n}' for l in('derecha','izquierda') for n in N}|{'mansa horquilla derecha','mansa horquilla izquierda'}
def orden(t):
    m=re.search('derecha|izquierda',t)
    if not m:return(9,)
    n=next((i for i,x in enumerate(N) if re.search(r'(derecha|izquierda) '+x,t)),-1);return(0 if m[0]=='derecha' else 1,n,len(t),t)
C=sorted(H,key=orden);O=[];K=[];k=0
def sec(t,nota,L):
    global k;O.append('\n'+'='*46+'\n'+t+'\n'+nota+'\n'+'='*46)
    for c,x in L:
        if c is None:O.append('\n- '+x);continue
        k+=1;O.append(f'{k}. {x}');K.append([k,c,x])
for l,t in((0,'1. CURVAS A LA DERECHA'),(1,'2. CURVAS A LA IZQUIERDA')):sec(t,'De corrido, rápido y claro, sin pausas en el medio.',[('n:'+x,x[0].upper()+x[1:]) for x in C if orden(x)[0]==l])
sec('3. LOMAS','Aviso de que el auto va a saltar.',[('n:rasante, agarrate','Rasante, agarrate')])
sec('4. PALABRAS SUELTAS','Con el mismo tono que las curvas. Se usan para armar las que falten.',[('n:'+x,x[0].upper()+x[1:]) for x in('larga','corta','abre','cierra fiero','a uno','a dos','a tres','a cuatro','a cinco','dale nomás')])
sec('5. DISTANCIAS','Metros hasta la curva que sigue. Mismo tono que las curvas.',[(f'd{a}:0',b) for a,b in((30,'Treinta'),(50,'Cincuenta'),(80,'Ochenta'),(100,'Cien'),(150,'Ciento cincuenta'),(200,'Doscientos'))])
sec('6. CUENTA DE LARGADA','Firme, cada número por separado.',[(f'n{i}:0',N[i-1].capitalize()) for i in(5,4,3,2,1)]+[('ya:0','¡Dale, dale, dale!'),('ya:1','¡Metele, metele!')])
F=json.load(open('voz/frases.json'));A={'Llegamo':'Llegamos','llegamo':'llegamos','Salimo':'Salimos','arrancamo':'arrancamos','vamo':'vamos','Vamo':'Vamos','dimo':'dimos','fuimo':'fuimos','Quedamo':'Quedamos','Venimo':'Venimos','venimo':'venimos','volamo':'volamos','Pinchamo':'Pinchamos','hacé':'hacés'}
f=lambda t:re.sub(r'\w+',lambda m:A.get(m[0],m[0]),t).replace('llegamos entero!','llegamos enteros!')
M=[('menu','Al abrir el juego. Con onda, saludando'),('prepara','Antes de largar'),('bien','Cuando venís manejando muy bien. Entusiasmado'),('mal','Cuando venís lento. Cargándolo'),('salto','En el aire. Gritado'),('golpe','Después de un golpe. Asustado'),('afuera','Cuando te vas del camino'),('contra','Cuando vas para el lado contrario'),('vuelco','Cuando el auto vuelca'),('vuelve','Cuando volvés al camino. Más tranquilo'),('goma','Se pincha una goma'),('rueda','Se sale una rueda'),('pieza','Se cae una parte del auto'),('humo','Sale humo del motor'),('roto','El auto no da más. Resignado'),('llega','Al llegar a la meta. Festejando'),('record','Cuando hacés récord. Eufórico'),('pausa','Al poner pausa')]
L=[]
for c,d in M:
    L.append((None,d))
    for i,t in enumerate(F[c]):L.append((f'{c}:{i}',f(t)))
    if c=='rueda':L+=[(None,'NUEVAS, para la rueda de auxilio'),('auxilio:0','¡Frená a un costado que la cambiamos!'),('auxilio:1','¡Pará, que tenemos la de auxilio!'),('puesta:0','¡Listo, rueda puesta! ¡Metele!'),('sinrueda:0','No hay más auxilio, che. ¡Llegá como puedas!')]
sec('7. FRASES','Con ganas, como en plena carrera. Arriba de cada grupo dice cuándo suena.',L)
T=f'''LILMO RALLY - GUION DEL COPILOTO
{k} frases en total

CÓMO GRABARLO
- Todo seguido en un solo archivo, en este orden. WAV mejor; MP3 de buena calidad también sirve.
- Dejar 1 segundo de silencio entre frase y frase.
- NO leer los números de la lista ni los títulos.
- Si una sale mal, repetirla entera: queda la última toma.
- Lugar silencioso, sin música, sin eco y sin efectos. El sonido de radio del casco se lo pone el juego.
- Misma distancia al micrófono y misma voz de principio a fin.
- También sirve un archivo por sección, o uno por frase con su número de nombre (001, 002...).
- Las frases de la sección 7 se pueden cambiar por otras parecidas. Las secciones 1 a 6 tienen que ir tal cual.
'''
open(sys.argv[2],'w').write(T+'\n'.join(O)+'\n');json.dump(K,open(sys.argv[3],'w'),ensure_ascii=False,indent=0)
