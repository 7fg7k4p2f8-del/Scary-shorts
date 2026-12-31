import sys,cv2,numpy as np
I=[cv2.imread(f'/tmp/r4/t_{n.replace(":","_")}.jpg') for n in sys.argv[1:]]; n=10; I+=[I[0]*0]*(-len(I)%n); cv2.imwrite('/tmp/r4/sh.jpg',np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
