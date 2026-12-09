@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
title Before Arriving at the Terminal 한글패치 v1.1.0
cd /d "%~dp0"
set "XD=%~dp0korean_patch\xdelta3.exe"
set "ERR=0"
echo ================================================
echo  Before Arriving at the Terminal 비공식 한국어 패치 v1.1.0
echo ================================================
echo.
if not exist "%XD%" (
  echo [오류] korean_patch 폴더를 찾을 수 없습니다.
  echo        압축 안의 파일을 모두 게임 폴더^(baatt^)에 풀었는지 확인해 주세요.
  goto :end
)
set "MAIN="
for /d %%D in ("*_Data") do set "MAIN=%%~fD"
set "SIDE="
for /d %%D in ("side_story\*_Data") do set "SIDE=%%~fD"
if not defined MAIN (
  echo [오류] 게임 데이터 폴더를 찾을 수 없습니다.
  echo        이 파일을 게임 폴더^(baatt^) 안에서 실행해 주세요.
  echo        Steam 라이브러리에서 게임 우클릭 - 관리 - 로컬 파일 보기
  goto :end
)
echo [본편]
call :apply "%MAIN%\data.unity3d" main_data 14e346e882b97a865a1eade61f2f459b 57b6196ae92e6945ce6648ad904fa33e 5c6a8b70c8cb83e469522bb9dd34e11e
call :apply "%MAIN%\il2cpp_data\Metadata\global-metadata.dat" main_meta 3d26fcf44019d8b557c0ba5b809813d5 9fbcfe11906a10f3a8656bf1acdd7315 9fbcfe11906a10f3a8656bf1acdd7315
echo.
echo [사이드 스토리]
if not defined SIDE (
  echo [오류] side_story 폴더를 찾을 수 없습니다.
  set "ERR=1"
) else (
  call :apply "%SIDE%\data.unity3d" side_data f8071cdcd43918e3a65fed3f88a8350b 06c823bb1f9c6028344e4b05501fc52e b6356f0eb027df7ca52df0cc34bcab67
  call :apply "%SIDE%\il2cpp_data\Metadata\global-metadata.dat" side_meta d9c929a59e902cd6b2d611367a7ec868 d5cb4462abd442e5e5ae3579846d715f d5cb4462abd442e5e5ae3579846d715f
)
echo.
if "%ERR%"=="0" (
  echo 완료했습니다. 게임을 켜면 한국어로 나옵니다.
) else (
  echo 일부 파일을 적용하지 못했습니다. 위 메시지를 확인해 주세요.
  echo 게임 파일이 바뀌었다면 Steam에서 게임 우클릭 - 속성 - 설치된 파일 - "게임 파일 무결성 확인" 후 다시 실행해 주세요.
)
:end
echo.
pause
exit /b

:apply
set "F=%~1"
set "P=%~dp0korean_patch\%~2.xdelta"
set "NAME=%~nx1"
if not exist "%F%" (
  echo   [오류] !NAME! 파일이 없습니다.
  set "ERR=1"
  exit /b
)
call :md5 "%F%"
if /i "!H!"=="%~4" (
  echo   !NAME! : 이미 한글패치가 적용되어 있습니다.
  exit /b
)
if not "%~5"=="" if /i "!H!"=="%~5" (
  echo   [안내] !NAME! : 이전 버전 한글패치가 적용되어 있습니다.
  echo          Steam에서 게임 우클릭 - 속성 - 설치된 파일 - "게임 파일 무결성 확인"으로 원본을 되돌린 뒤 다시 실행해 주세요.
  set "ERR=1"
  exit /b
)
if /i not "!H!"=="%~3" (
  echo   [오류] !NAME! : 원본 파일과 다릅니다. 게임 버전이 다르거나 다른 패치가 적용된 상태입니다.
  set "ERR=1"
  exit /b
)
echo   !NAME! : 적용 중...
rem 일본어 경로를 xdelta3에 직접 넘기지 않도록 korean_patch 폴더에 복사해서 작업
set "T=%~dp0korean_patch"
copy /y "%F%" "%T%\src.tmp" >nul
"%XD%" -d -f -B 536870912 -s "%T%\src.tmp" "%P%" "%T%\out.tmp" >nul 2>&1
if errorlevel 1 (
  echo   [오류] !NAME! : 패치를 적용하지 못했습니다.
  del /q "%T%\src.tmp" "%T%\out.tmp" 2>nul
  set "ERR=1"
  exit /b
)
del /q "%T%\src.tmp"
call :md5 "%T%\out.tmp"
if /i not "!H!"=="%~4" (
  echo   [오류] !NAME! : 적용 결과가 맞지 않습니다.
  del /q "%T%\out.tmp"
  set "ERR=1"
  exit /b
)
move /y "%T%\out.tmp" "%F%" >nul
echo   !NAME! : 완료
exit /b

:md5
set "H="
for /f "skip=1 delims=" %%h in ('certutil -hashfile "%~1" MD5') do (
  if not defined H set "H=%%h"
)
set "H=!H: =!"
exit /b
