import sys,cv2,numpy as np
I=[cv2.imread(f'/tmp/r3/t_{n.split(":")[0]}.jpg') for n in sys.argv[1:]]; I=[i for i in I if i is not None]; n=7; I+=[I[0]*0]*(-len(I)%n); cv2.imwrite('/tmp/r3/sh.jpg',np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
