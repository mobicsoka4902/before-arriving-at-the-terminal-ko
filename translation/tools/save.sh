#!/bin/bash
# 검사 → 빌드 → /mnt/user-data/outputs/baatt/ 에 결과와 작업 압축 파일
# 사용: bash tools/save.sh [main|side]   (생략하면 둘 다)
set -e
cd /home/claude/baatt_ko
python3 tools/check.py | tail -1 | grep -q 'bad 0' || { python3 tools/check.py | tail -8; exit 1; }
python3 tools/build.py "$@"
for g in ${@:-main side}; do mkdir -p /mnt/user-data/outputs/baatt/$g; cp out/$g/* /mnt/user-data/outputs/baatt/$g/; done
cd /home/claude && rm -f /mnt/user-data/outputs/baatt/BAATT_ko_work.zip && zip -qr /mnt/user-data/outputs/baatt/BAATT_ko_work.zip baatt_ko -x 'baatt_ko/out/*' '*/__pycache__/*'
python3 /home/claude/baatt_ko/tools/status.py | tail -1
ls -l /mnt/user-data/outputs/baatt /mnt/user-data/outputs/baatt/*/
