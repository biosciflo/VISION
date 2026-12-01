"""Build and check native VISION 1.0.4 standalone packages."""
import argparse
import hashlib
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import zipfile

parser = argparse.ArgumentParser()
parser.add_argument('--source', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--source-commit', required=True)
args = parser.parse_args()
source = args.source.resolve()
output = Path(os.path.abspath(str(args.output)))
output.mkdir(parents=True, exist_ok=True)
assert args.source_commit == 'e319fdd0d6ddc77b3d143c3885675e14ae91757e'
assert platform.machine().lower() in ('amd64', 'x86_64'), platform.machine()
for line in (source / 'SHA256SUMS.txt').read_text().splitlines():
    expected, relative = line.split('  ', 1)
    assert hashlib.sha256((source / relative).read_bytes()).hexdigest() == expected, relative

is_mac = sys.platform == 'darwin'
assert is_mac or sys.platform == 'win32'
label = 'macOS_Intel' if is_mac else 'Windows_x64'
name = 'VISION_1_0_4_' + label
stage = output / name
stage.mkdir()
smoke_hook = Path(__file__).resolve().with_name('smoke_hook.py')
assert smoke_hook.is_file(), smoke_hook
cmd = [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean',
       '--onedir', '--windowed', '--name', 'VISION',
       '--distpath', str(output / 'dist'), '--workpath', str(output / 'build'),
       '--specpath', str(output / 'spec'),
       '--runtime-hook', str(smoke_hook),
       '--copy-metadata', 'nd2reader',
       '--add-data', str(source / 'ui') + os.pathsep + 'ui']
for package in ('aicsimageio', 'palettable', 'seaborn_image', 'xmlschema', 'ome_types',
                'xsdata', 'xsdata_pydantic_basemodel'):
    cmd.extend(['--collect-all', package])
for module in ('skimage.filters._gaussian', 'skimage.filters._window',
               'skimage.filters.thresholding', 'skimage.filters.edges',
               'sklearn.metrics._pairwise_distances_reduction._datasets_pair',
               'sklearn.metrics._pairwise_distances_reduction._middle_term_computer'):
    cmd.extend(['--hidden-import', module])
if is_mac:
    cmd.extend(['--target-architecture', 'x86_64',
                '--osx-bundle-identifier', 'org.biosciflo.vision'])
else:
    cmd.extend(['--icon', str(source / 'ui/icon.ico')])
cmd.append(str(source / 'VISION_V1.0.4.py'))
subprocess.run(cmd, check=True, cwd=source)

if is_mac:
    app = stage / 'VISION.app'
    shutil.copytree(output / 'dist/VISION.app', app, symlinks=True)
    executable = app / 'Contents/MacOS/VISION'
    subprocess.run(['codesign', '--verify', '--deep', '--strict', str(app)], check=True)
else:
    app = stage / 'VISION'
    shutil.copytree(output / 'dist/VISION', app)
    executable = app / 'VISION.exe'

for filename in ('LICENSE.txt', 'THIRD_PARTY_NOTICES.md'):
    shutil.copyfile(source / filename, stage / filename)
distributions = []
for dist in sorted(metadata.distributions(), key=lambda d: d.metadata.get('Name', '').lower()):
    package_name = dist.metadata['Name']
    distributions.append({'name': package_name, 'version': dist.version,
                          'license': dist.metadata.get('License-Expression') or dist.metadata.get('License')})
    for file in dist.files or []:
        if file.name.upper().startswith(('LICENSE', 'COPYING', 'NOTICE')):
            original = Path(dist.locate_file(file))
            if original.is_file():
                safe_parts = [part if part != '..' else '_parent'
                              for part in file.parts if part not in ('/', '\\', '.')]
                target = stage / 'DEPENDENCY_LICENSES' / package_name / Path(*safe_parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(original, target)
(stage / 'DEPENDENCIES.json').write_text(json.dumps(distributions, indent=2), encoding='utf-8')
readme = '''VISION 1.0.4 — standalone application

Extract the ENTIRE archive before starting the application.
Python does not need to be installed separately.

'''
if is_mac:
    readme += '''macOS Intel (x86_64): open VISION.app.
Apple Silicon needs Rosetta 2; native ARM execution has not been tested.
The app is ad-hoc signed, without an Apple Developer signature or notarization.
macOS may require approval through Privacy & Security for this downloaded app.
Use the standard app-specific approval process if you trust this release.
'''
else:
    readme += '''Windows x64: open VISION/VISION.exe.
Keep the _internal directory beside VISION.exe. Do not copy just the EXE.
The executable has no commercial code-signing certificate.
'''
readme += '''
Source and original user guide: https://github.com/biosciflo/VISION
Release: https://github.com/biosciflo/VISION/releases/tag/V1.0.4
Source commit: e319fdd0d6ddc77b3d143c3885675e14ae91757e

The frozen application was checked for MainWindow construction and event-loop
startup on its native GitHub-hosted runner with Qt's offscreen platform.
This does not revalidate scientific calculations, microscopy readers or the
visual layout. The included Python dependencies retain their own licenses.
'''
(stage / 'README.txt').write_text(readme, encoding='utf-8')
(stage / 'BUILD_INFO.json').write_text(json.dumps({
    'source_commit': args.source_commit, 'python': sys.version,
    'platform': platform.platform(), 'machine': platform.machine(),
    'pyinstaller': metadata.version('pyinstaller'),
    'builder_commit': os.environ.get('GITHUB_SHA'),
    'workflow_run': os.environ.get('GITHUB_RUN_ID')}, indent=2), encoding='utf-8')

def smoke(binary, cwd, result_name):
    result = output / result_name
    env = dict(os.environ, QT_QPA_PLATFORM='offscreen', MPLBACKEND='Qt5Agg',
               VISION_STARTUP_CHECK='1', VISION_STARTUP_RESULT=str(result))
    process = subprocess.run([str(binary)], cwd=cwd, env=env, timeout=90,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if process.stdout:
        print(process.stdout.decode(errors='replace'), flush=True)
    report = json.loads(result.read_text()) if result.exists() else {
        'result': 'FAIL', 'error': 'No startup result was written',
        'returncode': process.returncode}
    print(json.dumps(report), flush=True)
    assert process.returncode == 0 and report['result'] == 'PASS' and report.get('frozen') is True, report

smoke(executable, stage, 'Startup_Check.json')
archive = output / (name + '.zip')
if is_mac:
    # ditto preserves framework symlinks, executable bits and bundle metadata.
    subprocess.run(['ditto', '-c', '-k', '--sequesterRsrc', '--keepParent',
                    str(stage), str(archive)], check=True)
    extracted = output / 'extracted'
    subprocess.run(['ditto', '-x', '-k', str(archive), str(extracted)], check=True)
    extracted_app = extracted / name / 'VISION.app'
    subprocess.run(['codesign', '--verify', '--deep', '--strict', str(extracted_app)], check=True)
    smoke(extracted_app / 'Contents/MacOS/VISION', extracted / name, 'Extracted_Startup_Check.json')
else:
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as z:
        for path in sorted(stage.rglob('*')):
            if path.is_file():
                z.write(path, name + '/' + path.relative_to(stage).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        z.extractall(output / 'extracted')
    smoke(output / 'extracted' / name / 'VISION/VISION.exe',
          output / 'extracted' / name, 'Extracted_Startup_Check.json')
digest = hashlib.sha256(archive.read_bytes()).hexdigest()
(output / (name + '.zip.sha256')).write_text(digest + '  ' + archive.name + '\n', encoding='utf-8')
print(json.dumps({'archive': archive.name, 'bytes': archive.stat().st_size,
                  'sha256': digest, 'startup': 'PASS', 'extracted_startup': 'PASS'}), flush=True)
