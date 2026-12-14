
import sys,os,subprocess,time
sys.path.insert(0,'/workspace/mosaic2/v2')
from multiprocessing import Pool
OUT='/workspace/mosaic2/v2/chunks'
os.makedirs(OUT,exist_ok=True)
CH=30
def work(ci):
    import frame2
    fn=f'{OUT}/c{ci:03d}.mp4'
    if os.path.exists(fn) and os.path.getsize(fn)>1000: return ci
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','2160x2160','-r','60','-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-x264-params','keyint=30:min-keyint=30:scenecut=0','-an',fn+'.part.mp4'],stdin=subprocess.PIPE)
    for k in range(ci*CH,(ci+1)*CH):
        im=frame2.render_frame(k)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    os.rename(fn+'.part.mp4',fn)
    print('done',ci,time.strftime('%H:%M:%S'),flush=True)
    return ci
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 8
    order=list(range(900//CH))
    with Pool(n) as pool:
        for r in pool.imap_unordered(work,order): pass
    print('ALL DONE',flush=True)
