import os,sys,subprocess
S=os.path.dirname(os.path.abspath(__file__))
for n in ('scan_static_20','exact_one_moves_above','exact_blend_50','exact_translucent_300'):
    r=[]
    for sc,k in (('0','1'),('1','0'),('1','1')):
        e=dict(os.environ,RENDER_NULL='1',SWF_HIGH_SCAN='2',SWF_HIGH_SCENE=sc,SWF_SCENE_KEEP=k,CAPTURE_OUTPUT_DIR=S+'/cgt',LP_NUM_THREADS='1')
        p=subprocess.Popen([f'{S}/bk2/bench/{n}/test_run'],cwd=S+'/cgt',env=e,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); _,_,u=os.wait4(p.pid,0); r.append(u.ru_maxrss/1024)
    print(n,'MB: scene off %.1f, on without keeping %.1f, with %.1f'%tuple(r))
