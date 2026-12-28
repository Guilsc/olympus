"""Reviewable text project. Never execute generated code in the gateway."""
import ast, json, re, os, tempfile
from pathlib import Path

CONTRACT=(' For this project put the entire implementation in output as ONE string. '
          'Start each file with a line exactly @@FILE path (no colon), then the complete plain file content on following lines. '
          'No wrapping Markdown fences or prose. Include README.md with usage and acceptance tests, '
          'the runnable implementation and the requested sample result. Use 2 to 20 files, safe relative paths only, '
          'no secrets, dependencies with installation hooks or network actions. Keep output under 22000 characters. '
          'Do not claim execution.')

def parse(text,*,existing=False):
    parts=re.split(r'(?m)^@@FILE ([A-Za-z0-9_./-]+)\n',text.replace('\r\n','\n'))
    if parts[0].strip() or not (3 if existing else 5)<=len(parts)<=41: raise ValueError('Invalid project envelope')
    files={}
    for name,content in zip(parts[1::2],parts[2::2]):
        if (not content.strip() or chr(0) in content or len(name)>180 or
            not all(re.fullmatch('[A-Za-z0-9_][a-zA-Z0-9_.-]{0,79}',s) for s in name.split('/')) or
            name.casefold() in {k.casefold() for k in files} or
            Path(name).suffix.lower() not in '.md .txt .csv .json .py .js .css .html .ts .jsx .tsx .yaml .yml .toml .sql .xml .go .rs .java .vue .mjs'.split()):
            raise ValueError('Invalid file')
        if name.endswith('.py'): ast.parse(content)
        if name.endswith('.json'): json.loads(content)
        files[name]=content
    if (not existing and 'README.md' not in files) or any(str(p) in files for n in files for p in Path(n).parents):
        raise ValueError('Missing README or conflicting paths')
    return files

def publish(record,root):
    files=parse(record['preview'])
    parent=root/'approved'/record['initiative_id']
    if parent.resolve()!=parent: raise ValueError('Unsafe destination')
    parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    target=parent/'project'
    if target.is_symlink(): raise ValueError('Invalid target')
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=parent) as tmp:
            for name,value in files.items():
                dest=Path(tmp)/name
                dest.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
                with dest.open('x') as out:
                    out.write(value)
                    out.flush()
                    os.fsync(out.fileno())
            os.rename(tmp,target)
    for name,value in files.items():
        path=target/name
        if path.resolve()!=path or not path.is_file() or path.read_text()!=value: raise ValueError('Project conflict')
    return f'Projeto aprovado. {len(files)} arquivos em /opt/shared/artifacts/olympus/approved/{parent.name}/project/ na VPS.'
