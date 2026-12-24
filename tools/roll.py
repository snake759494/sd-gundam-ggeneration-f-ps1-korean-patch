import sys;sys.path.insert(0,'scripts')
from tour import *
print(start()); c('wr 80139144 90e4040800000000;wr 801391ec 90e4040800000000;wr 80139220 90e4040800000000;wr 80129b04 '+'40921380'*7); c('p o;w 2;p o;w 3')
F=[]
for i in range(16): F.append(img()); c('w 3.5')
sheet(F,'orig/w/roll.png'); c('quit')
