"""Publish generated files only. Keep the source working tree on main."""
import os
import subprocess
import tempfile
from pathlib import Path
from build_pages import build, OUT, ROOT

def git(*args,env=None):
    return subprocess.check_output(['git',*args],cwd=ROOT,env=env,text=True).strip()

if __name__=='__main__':
    if git('status','--porcelain'):
        raise SystemExit('Commit the source changes before publishing')
    build()
    with tempfile.TemporaryDirectory() as folder:
        env={**os.environ,'GIT_INDEX_FILE':str(Path(folder)/'index'),'GIT_WORK_TREE':str(OUT)}
        git('read-tree','--empty',env=env)
        git('add','-A','--','.',env=env)
        paths=git('ls-files',env=env).splitlines()
        assert 'index.html' in paths and '.nojekyll' in paths
        assert not any(f.startswith(('private/','data/')) or f.endswith(('.gs','.py','.command','.env','.json')) for f in paths)
        tree=git('write-tree',env=env)
        parent=[]
        if git('ls-remote','--heads','origin','gh-pages'):
            git('fetch','origin','gh-pages')
            parent=['-p',git('rev-parse','FETCH_HEAD')]
            if tree==git('rev-parse','FETCH_HEAD^{tree}'):
                raise SystemExit('Pages is up to date')
        commit=git('commit-tree',tree,*parent,'-m','Publish Hương Tết '+git('rev-parse','--short','HEAD'))
        git('push','origin',commit+':refs/heads/gh-pages')
        print('Published',commit,len(paths),'files')
