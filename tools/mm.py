# 여러 스크린샷을 2열로 모음(각 640x448로 맞춤)
import sys
from PIL import Image
o,*f=sys.argv[1:]
I=[Image.open(x).convert('RGB') for x in f]
I=[(i.crop((0,0,640,448)) if i.width>700 else i.resize((640,round(i.height*640/i.width)))) for i in I]
c=min(2,len(I)); H=max(i.height for i in I); m=Image.new('RGB',(640*c,H*((len(I)+c-1)//c)))
for k,i in enumerate(I): m.paste(i,(k%c*640,k//c*H))
m.save(o)
