import sys;from PIL import Image,ImageDraw
S='/tmp/juegos/';o,c,w,*L=sys.argv[1:];c=int(c);w=int(w);I=[Image.open(S+n).convert('RGB') for n in L];h=int(w*I[0].height/I[0].width);s=Image.new('RGB',(c*w,(len(L)+c-1)//c*h))
for i,m in enumerate(I):s.paste(m.resize((w-3,h-3)),(i%c*w,i//c*h));ImageDraw.Draw(s).text((i%c*w+5,i//c*h+4),L[i][3:-4],fill=(255,255,0))
s.save(S+o,quality=88)
