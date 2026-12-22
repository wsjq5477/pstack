import argparse, hashlib, json, pathlib, os, stat, sys
HERE=pathlib.Path(__file__).resolve().parent
NAMES={'automate-me','reflect','create-verification-skill','maintain-verification-skill','unslop','pstack-eval','project-handoff'}
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def safe(root, rel):
    p=root
    for part in pathlib.PurePosixPath(rel).parts:
        if part in ('..','.','') or ':' in part: raise RuntimeError(f'unsafe path {rel}')
        p=p/part
        if p.exists() or p.is_symlink():
            info=p.lstat()
            if p.is_symlink() or getattr(info,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024): raise RuntimeError(f'link/reparse point refused: {p}')
    if not p.resolve().is_relative_to(root): raise RuntimeError(f'outside project: {p}')
    return p
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('action',choices=['install','rollback'])
    ap.add_argument('--project',required=True)
    ap.add_argument('--apply',action='store_true')
    args=ap.parse_args()
    root=pathlib.Path(args.project).resolve(strict=True)
    if not root.is_dir() or root==pathlib.Path.home().resolve() or not (root/'.git').exists():
        raise RuntimeError('Choose the root of a specific existing Git project; home is not permitted.')
    manifest=safe(root,'.pstack/pstack-kit-manifest.json')
    source=json.loads((HERE/'SOURCE.json').read_text(encoding='utf-8'))
    if args.action=='install':
        if manifest.exists(): raise RuntimeError('Already installed; rollback first.')
        for n in NAMES:
            if safe(root,'.agents/skills/'+n).exists(): raise RuntimeError('Same-name skill exists; refusing overwrite: '+n)
        files={}
        for rel,sha in source['files'].items():
            if rel=='PSTACK-LICENSE.txt': dest='.pstack/PSTACK-LICENSE.txt'
            elif rel.startswith('skills/') and rel.split('/')[1] in NAMES: dest='.agents/'+rel
            else: raise RuntimeError('Unexpected source file '+rel)
            src=safe(HERE,rel); dst=safe(root,dest)
            if digest(src)!=sha or dst.exists(): raise RuntimeError('Hash mismatch or existing destination: '+rel)
            files[dest]=(src,sha)
        print('INSTALL',root,'files=',len(files),'apply=',args.apply)
        if not args.apply:return
        written=[]
        try:
            for dest,(src,sha) in files.items():
                dst=safe(root,dest); dst.parent.mkdir(parents=True,exist_ok=True)
                with dst.open('xb') as f:f.write(src.read_bytes())
                written.append(dst)
                if digest(dst)!=sha: raise RuntimeError('copy hash mismatch')
            manifest.parent.mkdir(parents=True,exist_ok=True)
            with manifest.open('x',encoding='utf-8') as f:json.dump({'source':source['commit'],'files':{k:v[1] for k,v in files.items()}},f,indent=2)
        except BaseException:
            for dst in reversed(written):
                if dst.exists():dst.unlink()
            raise
    else:
        installed=json.loads(manifest.read_text(encoding='utf-8'))
        files=installed['files']
        expected={('.pstack/PSTACK-LICENSE.txt' if r=='PSTACK-LICENSE.txt' else '.agents/'+r):h for r,h in source['files'].items()}
        if installed['source']!=source['commit'] or files!=expected:raise RuntimeError('Manifest differs from this kit; refusing rollback.')
        paths=[]
        for rel,sha in files.items():
            p=safe(root,rel)
            if not p.is_file() or digest(p)!=sha:raise RuntimeError('Changed or missing installed file; refusing rollback: '+rel)
            paths.append(p)
        print('ROLLBACK',root,'files=',len(paths),'apply=',args.apply)
        if not args.apply:return
        for p in paths:p.unlink()
        manifest.unlink()
        # Remove only now-empty directories created for these skills, not unrelated content.
        dirs=set()
        for p in paths:
            q=p.parent
            while q!=root and q.is_relative_to(root):
                dirs.add(q);q=q.parent
        for q in sorted(dirs,key=lambda q:len(q.parts),reverse=True):
            try:q.rmdir()
            except OSError:pass
    print('DONE')
if __name__=='__main__':
    try:main()
    except Exception as e:print('ERROR:',e,file=sys.stderr);sys.exit(1)
