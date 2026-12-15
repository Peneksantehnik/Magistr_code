import os, subprocess, tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as f:
    env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull)
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=f,env=env,text=True,stderr=subprocess.STDOUT)
    git('init','-q')
    git('config','user.name','Local Student')
    git('config','user.email','student@example.invalid')
    git('config','commit.gpgsign','false')
    path=Path(f)/'plan.txt';path.write_text('draft\n')
    git('add','plan.txt');git('commit','-qm','draft')
    path.write_text('ready\n')
    assert '+ready' in git('diff','--','plan.txt')
    git('add','plan.txt');git('commit','-qm','ready')
    assert not git('status','--porcelain')
    print(git('log','--format=%s').strip())
