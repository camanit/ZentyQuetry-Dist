@echo off
title ZentyQuetry Desktop Edition (Air-Gapped)
color 0B
cls

cd /d "%~dp0"

echo ===================================================================
echo   ZentyQuetry(TM) Sovereign Desktop Edition (Offline / Air-Gapped)
echo   NIST Post-Quantum Cryptography (PQC) & CBOM Management Engine
echo ===================================================================
echo.

if exist "ZentyQuetry.exe" (
    echo [*] Memulai Standalone Executable ZentyQuetry.exe...
    echo [*] URL Akses: http://127.0.0.1:9527/
    echo [*] Tekan Ctrl+C di jendela ini jika ingin menghentikan server.
    echo.
    ZentyQuetry.exe
    goto end
)

echo [ERROR] ZentyQuetry.exe tidak ditemukan di folder ini!
echo         Silakan unduh paket rilis ZentyQuetry-v2.0.0-windows-x64.zip.
pause
exit /b 1

:end
exit /b 0