"""빌드(cd tools && python build.py side main) 뒤 실행: xdelta → MD5 → bat 반영 → 검증 폴더에서 적용 시험 → zip.
python -I tools/release.py   (경로는 Windows 작업 PC 기준, BUILD_NOTES 5번)
각 단계는 실패하면 멈춤(assert). 판 번호는 VERSION."""
import hashlib, os, shutil, subprocess, sys, zipfile, re, pathlib

GAME = pathlib.Path(r'D:\Program Files (x86)\Steam\steamapps\common\baatt')
B = pathlib.Path(r'C:\baatt_build')
REPO = B / 'repo'; T = REPO / 'translation'; ORIG = B / 'orig'; WORK = B / 'xd'; VER = B / 'verify'
MAIN = 'ビフォー・アライビング・アット・ザ・ターミナル_Data'
SIDE = 'side_story/ビフォー・アライビング・アット・ザ・ターミナル SideStory_Data'
FILES = {  # key: (rel path, original md5, out path)
    'main_data': (f'{MAIN}/data.unity3d', '14e346e882b97a865a1eade61f2f459b', T/'out/main/data.unity3d'),
    'main_meta': (f'{MAIN}/il2cpp_data/Metadata/global-metadata.dat', '3d26fcf44019d8b557c0ba5b809813d5', T/'out/main/global-metadata.dat'),
    'side_data': (f'{SIDE}/data.unity3d', 'f8071cdcd43918e3a65fed3f88a8350b', T/'out/side/data.unity3d'),
    'side_meta': (f'{SIDE}/il2cpp_data/Metadata/global-metadata.dat', 'd9c929a59e902cd6b2d611367a7ec868', T/'out/side/global-metadata.dat'),
}
XD = REPO / 'korean_patch/xdelta3.exe'
VERSION = '1.1.0'

def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''): h.update(c)
    return h.hexdigest()

def step(name): print(f'\n=== {name}', flush=True)

step('1. 원본 확인')
for k,(rel,om,_) in FILES.items(): assert md5(ORIG/rel)==om, k

step('2. xdelta 만들기')
WORK.mkdir(exist_ok=True)
new_md5 = {}
for k, (rel, om, out) in FILES.items():
    src = WORK / f'orig_{k}.bin'; shutil.copyfile(ORIG / rel, src)
    dst = WORK / f'new_{k}.bin'; shutil.copyfile(out, dst)
    subprocess.run([str(XD), '-e', '-f', '-B', '536870912', '-s', str(src), str(dst), str(WORK / f'{k}.xdelta')], check=True)
    new_md5[k] = md5(dst)
    # 왕복 확인
    subprocess.run([str(XD), '-d', '-f', '-B', '536870912', '-s', str(src), str(WORK / f'{k}.xdelta'), str(WORK / 'rt.bin')], check=True)
    assert md5(WORK / 'rt.bin') == new_md5[k]
    print(k, 'new md5', new_md5[k], 'xdelta', (WORK / f'{k}.xdelta').stat().st_size)
(WORK / 'rt.bin').unlink()

step('3. bat 적용 후 MD5 교체, xdelta 교체')
bat = REPO / '한글패치_적용.bat'
s = bat.read_bytes().decode('utf-8')
for k, (rel, om, _) in FILES.items():
    pat = re.compile(rf'( {k} {om} )([0-9a-f]{{32}})(?= [0-9a-f]{{32}})')
    assert len(pat.findall(s)) == 1, k
    s = pat.sub(lambda m: m.group(1) + new_md5[k], s)
assert '\r\n' in s
bat.write_bytes(s.encode('utf-8'))
for k in FILES: shutil.copyfile(WORK / f'{k}.xdelta', REPO / 'korean_patch' / f'{k}.xdelta')

step('4. 검증 폴더 준비 (C:\\baatt_build\\verify)')
if VER.exists(): shutil.rmtree(VER)
for k, (rel, om, _) in FILES.items():
    d = VER / rel; d.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(ORIG / rel, d)
shutil.copytree(REPO / 'korean_patch', VER / 'korean_patch')
shutil.copyfile(bat, VER / '한글패치_적용.bat')
shutil.copyfile(bat, VER / 'apply.bat')   # 한글 이름 bat는 cmd에 바로 안 넘어감
r = subprocess.run(['cmd', '/c', str(VER / 'apply.bat')], cwd=VER, input=b'\r\n', capture_output=True)
print(r.stdout.decode('utf-8', 'replace'))
for k, (rel, om, _) in FILES.items():
    m = md5(VER / rel); print(k, m, 'OK' if m == new_md5[k] else 'FAIL'); assert m == new_md5[k]

step('5. zip')
newz = REPO / f'release/BAATT_한글패치_v{VERSION}.zip'
def blob(rel): return subprocess.run(['git','show',f'HEAD:{rel}'],cwd=REPO,capture_output=True,check=True).stdout
with zipfile.ZipFile(newz, 'w', zipfile.ZIP_DEFLATED) as z:
    z.write(bat, '한글패치_적용.bat')
    for n in ['main_data.xdelta', 'main_meta.xdelta', 'side_data.xdelta', 'side_meta.xdelta', 'xdelta3.exe']:
        z.write(REPO / 'korean_patch' / n, f'korean_patch/{n}')
    for n in ['xdelta3_COPYING.txt', 'xdelta3_README.txt']:
        z.writestr(f'korean_patch/{n}', blob(f'korean_patch/{n}'))
for i in zipfile.ZipFile(newz).infolist(): print(i.filename, i.file_size)
print('zip', newz.stat().st_size)
print('NEW_MD5', new_md5)
