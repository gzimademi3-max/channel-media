import sys,os; os.chdir('/home/claude/g/mix'); sys.path.insert(0,'.'); import hell,importlib
for a in sys.argv[1:]:
    m,n,o=a.split(':'); importlib.import_module(m).make(int(n),f'/home/claude/g/mix/out/{o}.mp4'); print('ok',o,flush=True)
