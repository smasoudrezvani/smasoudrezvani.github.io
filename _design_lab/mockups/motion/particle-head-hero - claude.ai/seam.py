import subprocess,sys,numpy as np,cv2
def fr(f):
    b=subprocess.check_output(['ffmpeg','-v','error','-i',f,'-vf','select=lt(n\\,8)+gte(n\\,232)','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','gray','-'])
    return np.frombuffer(b,'u1').reshape(-1,1080,1440)
m=fr('build/master.mkv')
for f in ['build/master.mkv']+sys.argv[1:]:
    a=fr(f); o=list(range(8,16))+list(range(8))
    d=[cv2.absdiff(a[o[i]],a[o[i+1]]).mean() for i in range(15)]
    print(f); print('  step 232..239 |SEAM| 0..7:',' '.join(('['+f'{x:.2f}'+']') if i==7 else f'{x:.2f}' for i,x in enumerate(d)))
    print('  error vs master:          ',' '.join(f'{cv2.absdiff(a[k],m[k]).mean():.2f}' for k in o))
