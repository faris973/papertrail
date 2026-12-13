import shutil
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = here.parent
stage = Path(sys.argv[1])
runtime = stage/'runtime'
for name in ['app.py', 'vision.py', 'papertrail_search.py', 'previews.py']:
    shutil.copyfile(root/name, runtime/name)
shutil.copyfile(root/'LICENSE', runtime/'PAPERTRAIL-LICENSE.txt')
shutil.copyfile(here/'desktop.py', runtime/'desktop.py')
shutil.copytree(root/'static', runtime/'static', dirs_exist_ok=True)
with (stage/'remove-files.nsh').open('w', encoding='utf-8-sig') as script:
    for path in sorted([runtime, *runtime.rglob('*')], reverse=True):
        if '__pycache__' in path.parts or path.suffix == '.pyc':
            continue
        command = 'RMDir' if path.is_dir() else 'Delete'
        name = str(path.relative_to(stage)).replace('$', '$$')
        print(f'{command} "$INSTDIR\\{name}"', file=script)
