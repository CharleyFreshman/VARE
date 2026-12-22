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

git fetch origin main
if errorlevel 1 (
    echo [ERROR] fetch failed.
    pause
    exit /b 1
)

git rebase origin/main
if errorlevel 1 (
    echo.
    echo [CONFLICT] web edits conflict with local edits, auto-sync stopped.
    echo   To discard local rebase:  git rebase --abort
    echo   To resolve manually:      fix conflicts, then git add -A and git rebase --continue
    pause
    exit /b 1
)

git push origin HEAD:main
if errorlevel 1 (
    echo.
    echo [ERROR] push failed. Run "git pull --rebase origin main" and retry.
    pause
    exit /b 1
)

echo Done.
pause
endlocal
