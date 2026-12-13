"""Stage only pinned distributions and public model assets. Never copy a user's library."""
import hashlib
from importlib.metadata import distribution
from pathlib import Path
import shutil
import sys
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
import vision

def verify(path, digest):
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != digest.lower():
            raise ValueError(f'Unexpected checksum for {path.name}')

def prepare(archive, out):
    verify(archive, '4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3')
    out.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(archive) as source:
        source.extractall(out)
    (out/'python312._pth').write_text('.\npython312.zip\npackages\n', encoding='ascii')
    for line in (HERE/'requirements.lock').read_text().splitlines():
        name, version = line.split('==')
        dist = distribution(name)
        if dist.version != version:
            raise ValueError(f'Build environment must have {line}')
        for rel in dist.files:
            if '..' in rel.parts or rel.is_absolute() or rel.suffix in {'.pyc', '.lib', '.pdb'}:
                continue
            if rel.name in {'direct_url.json', 'RECORD'} or rel.parts[:2] == ('torch','include'):
                continue
            target = out/'packages'/rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(dist.locate_file(rel), target)
    folder = Path('models--'+vision.MODEL_ID.replace('/', '--'))/'snapshots'/vision.REVISION
    dest = out/'models'/folder
    dest.mkdir(parents=True)
    for line in (HERE/'model.sha256').read_text().splitlines():
        digest, filename = line.split()
        source = vision.CACHE/folder/filename
        verify(source, digest)
        shutil.copyfile(source, dest/filename)
    shutil.copyfile(HERE/'CLIP-LICENSE.txt', out/'CLIP-LICENSE.txt')
    shutil.copyfile(HERE/'requirements.lock', out/'dependencies.txt')

if __name__ == '__main__':
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
