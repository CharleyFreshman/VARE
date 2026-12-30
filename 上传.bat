@echo off
setlocal
REM Deploy script - push VARE to GitHub, rebasing on remote edits first.
REM NOTE: keep this file CRLF + ASCII only; cmd.exe mis-parses LF-only batch files.

set "PATH=%PATH%;D:\Git\cmd"
cd /d "D:\TraeCN\Garth\VARE"
if errorlevel 1 (
    echo [ERROR] cannot enter repo directory.
    pause
    exit /b 1
)

set "BRANCH="
for /f "delims=" %%b in ('git rev-parse --abbrev-ref HEAD') do set "BRANCH=%%b"
if not defined BRANCH (
    echo [ERROR] cannot detect current branch.
    pause
    exit /b 1
)
if /i "%BRANCH%"=="main" goto :bad_branch
if /i "%BRANCH%"=="master" goto :bad_branch

git add -A
git diff --cached --quiet
if errorlevel 1 (
    echo Changes found, committing...
    git commit -m "Update VARE benchmark"
    if errorlevel 1 (
        echo [ERROR] commit failed.
        pause
        exit /b 1
    )
) else (
    echo No changes to commit.
)

git fetch origin %BRANCH%
if errorlevel 1 (
    echo [ERROR] fetch failed.
    pause
    exit /b 1
)

git rebase origin/%BRANCH%
if errorlevel 1 (
    echo.
    echo [CONFLICT] web edits conflict with local edits, auto-sync stopped.
    echo   To discard local rebase:  git rebase --abort
    echo   To resolve manually:      fix conflicts, then git add -A and git rebase --continue
    pause
    exit /b 1
)

git push origin HEAD:%BRANCH%
if errorlevel 1 (
    echo.
    echo [ERROR] push failed. Run "git pull --rebase origin %BRANCH%" and retry.
    pause
    exit /b 1
)

echo Done.
pause
endlocal
goto :eof

:bad_branch
echo [ERROR] main/master is the original VARE and must never be uploaded.
echo   Switch to vare-cm first:  git checkout vare-cm
pause
exit /b 1
