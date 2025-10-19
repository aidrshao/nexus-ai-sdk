@echo off
REM Release Script for Nexus AI SDK v0.2.2 (Windows)
REM Usage: release_v0.2.2.bat

setlocal enabledelayedexpansion

echo.
echo ========================================
echo 🚀 Starting Release Process for v0.2.2
echo ========================================
echo.

set VERSION=0.2.2

echo 📋 Step 1: Pre-flight Checks
echo ----------------------------

REM Check if we're in the right directory
if not exist "pyproject.toml" (
    echo ❌ Error: pyproject.toml not found. Are you in the project root?
    exit /b 1
)
echo ✅ In project root directory

REM Check version in __version__.py
findstr /C:"__version__ = \"0.2.2\"" nexusai\__version__.py >nul
if %errorlevel% neq 0 (
    echo ❌ Error: Version in __version__.py is not 0.2.2
    exit /b 1
)
echo ✅ Version file updated: %VERSION%

REM Check version in pyproject.toml
findstr /C:"version = \"0.2.2\"" pyproject.toml >nul
if %errorlevel% neq 0 (
    echo ❌ Error: Version in pyproject.toml is not 0.2.2
    exit /b 1
)
echo ✅ pyproject.toml version updated: %VERSION%

echo.
echo 📦 Step 2: Clean Previous Builds
echo --------------------------------

echo Removing old build artifacts...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
if exist *.egg-info rmdir /s /q *.egg-info
echo ✅ Build artifacts cleaned

echo.
echo 🔨 Step 3: Build Package
echo ------------------------

echo Building with poetry...
poetry build

if %errorlevel% neq 0 (
    echo ❌ Build failed
    exit /b 1
)

echo ✅ Build successful
echo Build artifacts:
dir dist\

echo.
echo 🧪 Step 4: Local Installation Test
echo ----------------------------------

echo Creating test environment...
python -m venv test_env

echo Installing built package...
call test_env\Scripts\activate.bat
pip install dist\keystone_ai-%VERSION%-py3-none-any.whl

echo Verifying installation...
python -c "import nexusai; print(nexusai.__version__)" > temp_version.txt
set /p INSTALLED_VERSION=<temp_version.txt
del temp_version.txt

if not "%INSTALLED_VERSION%"=="%VERSION%" (
    echo ❌ Version mismatch: installed %INSTALLED_VERSION%, expected %VERSION%
    call deactivate
    rmdir /s /q test_env
    exit /b 1
)
echo ✅ Installation successful: v%INSTALLED_VERSION%

REM Test basic import
python -c "from nexusai import NexusAIClient; print('Import test passed')"
if %errorlevel% neq 0 (
    echo ❌ Import test failed
    call deactivate
    rmdir /s /q test_env
    exit /b 1
)
echo ✅ Import test passed

REM Cleanup
call deactivate
rmdir /s /q test_env
echo ✅ Local test environment cleaned

echo.
echo 🎯 Step 5: Ready for PyPI
echo -------------------------
echo.
echo ⚠️ Manual steps required:
echo.
echo 1. Test PyPI (Optional but recommended):
echo    poetry config repositories.testpypi https://test.pypi.org/legacy/
echo    poetry publish -r testpypi
echo.
echo 2. Production PyPI:
echo    poetry publish
echo.
echo 3. Create Git Tag:
echo    git tag -a v%VERSION% -m "Release v%VERSION%"
echo    git push origin v%VERSION%
echo.
echo 4. Create GitHub Release:
echo    https://github.com/aidrshao/nexus-ai-sdk/releases/new
echo    - Tag: v%VERSION%
echo    - Title: v%VERSION% - Documentation Enhancement Release
echo    - Description: Copy from RELEASE_v%VERSION%.md
echo    - Attach: dist\*.whl and dist\*.tar.gz
echo.

set /p "REPLY=Do you want to publish to PyPI now? (y/N): "
if /i "%REPLY%"=="y" (
    echo.
    echo 📤 Publishing to PyPI...
    poetry publish

    if %errorlevel% eq 0 (
        echo ✅ Successfully published to PyPI!
        echo.
        echo 🎉 Release v%VERSION% is now live!
        echo.
        echo Next steps:
        echo 1. Create git tag: git tag -a v%VERSION% -m "Release v%VERSION%"
        echo 2. Push tag: git push origin v%VERSION%
        echo 3. Create GitHub Release
        echo 4. Notify teams
    ) else (
        echo ❌ PyPI publish failed
        exit /b 1
    )
) else (
    echo.
    echo ℹ️ Skipping PyPI publish
    echo You can publish later with: poetry publish
)

echo.
echo ==================================
echo 🎊 Release preparation complete!
echo ==================================
echo.
echo 📋 Checklist:
echo   [x] Version files updated
echo   [x] Package built
echo   [x] Local tests passed
echo   [ ] Published to PyPI (manual step)
echo   [ ] Git tag created (manual step)
echo   [ ] GitHub Release created (manual step)
echo.
echo See RELEASE_CHECKLIST_v%VERSION%.md for complete steps.
echo.

pause
