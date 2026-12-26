"""Several steps in one Blender, so one wait for the shared lock: blender/run.sh batch.py do="twin.py;look.py id=twin views=back,q;bake.py id=digital"
A step that fails is reported and the next one still runs."""
import sys, os, runpy, traceback, time
H = os.path.dirname(os.path.abspath(__file__)); a = sys.argv[sys.argv.index('--') + 1:]; steps = next(x for x in a if x.startswith('do='))[3:].split(';')
for st in steps:
    if st.startswith('+'):          # +command: a step outside Blender, in the project folder
        import subprocess; t = time.time(); r = subprocess.run(st[1:], shell=True, cwd=os.path.dirname(H), capture_output=True, text=True); [print('LOOK >', l[:220], flush=True) for l in (r.stdout + r.stderr).splitlines() if l.strip() and 'prune' not in l and 'quantize' not in l]
        if r.returncode: print('!! step failed:', st, flush=True)
        continue
    w = st.split(); sys.argv = sys.argv[:sys.argv.index('--') + 1] + w[1:]; t = time.time()
    try: runpy.run_path(f'{H}/{w[0]}', run_name='__main__')
    except BaseException as e: print('!! step failed:', st, flush=True); traceback.print_exc(); sys.stderr.flush()
    print('LOOK step', st[:60], round(time.time() - t, 1), 's', flush=True)
