# 경로 설정 — 새 환경에서는 ORIG 만 맞추면 됨 (원본 파일이 있는 곳)
import os
W='C:/baatt_build/repo/translation'
ORIG='C:/baatt_build/orig'
MAIN_DIR='ビフォー・アライビング・アット・ザ・ターミナル_Data'
SIDE_DIR='side_story/ビフォー・アライビング・アット・ザ・ターミナル SideStory_Data'
GAMES={
 'main':{'bundle':f'{ORIG}/{MAIN_DIR}/data.unity3d','meta':f'{ORIG}/{MAIN_DIR}/il2cpp_data/Metadata/global-metadata.dat'},
 'side':{'bundle':f'{ORIG}/{SIDE_DIR}/data.unity3d','meta':f'{ORIG}/{SIDE_DIR}/il2cpp_data/Metadata/global-metadata.dat'},
}
FONT=f'{W}/fonts/NanumGothic-BAATT.ttf'
# 게임 폴더(윈도우) 기준 상대 경로 — 배포용
DEV_ROOT=r'D:\Program Files (x86)\Steam\steamapps\common\baatt'
DEV={'main':{'bundle':MAIN_DIR.replace('/','\\')+r'\data.unity3d','meta':MAIN_DIR.replace('/','\\')+r'\il2cpp_data\Metadata\global-metadata.dat'},
     'side':{'bundle':SIDE_DIR.replace('/','\\')+r'\data.unity3d','meta':SIDE_DIR.replace('/','\\')+r'\il2cpp_data\Metadata\global-metadata.dat'}}
# 원본 그림 캐시(저장소 밖). imgsrc.py 가 원본 번들에서 뽑아 둠
CACHE='C:/baatt_build/cache'
