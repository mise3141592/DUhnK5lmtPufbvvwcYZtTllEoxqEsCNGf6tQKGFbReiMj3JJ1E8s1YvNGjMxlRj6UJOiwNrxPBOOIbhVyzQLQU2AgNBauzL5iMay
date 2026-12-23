@echo off
chcp 65001 > nul

:: 1. 경로 설정 (본인의 실제 경로로 수정하세요)
set "C:\Users\user\Downloads\Testcases"
set "REPO_DIR=C:\경로\hello"
set "TARGET_DIR=%REPO_DIR%\hello\fire"

:: 2. 대상 폴더가 없으면 생성
if not exist "%TARGET_DIR%" mkdir "%TARGET_DIR%"

:: 3. a 폴더의 모든 하위 폴더와 파일을 리포지토리로 복사 (변경/추가된 항목만 반영, 삭제된 항목 동기화)
robocopy "%SOURCE_DIR%" "%TARGET_DIR%" /MIR /XD .git

:: 4. Git 리포지토리로 이동 후 변경사항 확인 및 커밋/푸시
cd /d "%REPO_DIR%"
git add hello/fire

:: 변경사항이 있을 때만 커밋 실행
git diff-index --quiet HEAD --
if %errorlevel% neq 0 (
    git commit -m "Auto commit: %date% %time%"
    git push origin main
)
