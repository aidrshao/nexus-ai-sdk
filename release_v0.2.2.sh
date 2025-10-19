#!/bin/bash
# Release Script for Nexus AI SDK v0.2.2
# Usage: bash release_v0.2.2.sh

set -e  # Exit on error

echo "🚀 Starting Release Process for v0.2.2"
echo "======================================"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Version
VERSION="0.2.2"

echo ""
echo "📋 Step 1: Pre-flight Checks"
echo "----------------------------"

# Check if we're in the right directory
if [ ! -f "pyproject.toml" ]; then
    echo -e "${RED}❌ Error: pyproject.toml not found. Are you in the project root?${NC}"
    exit 1
fi
echo -e "${GREEN}✅ In project root directory${NC}"

# Check if version is updated
VERSION_FILE=$(grep "__version__" nexusai/__version__.py | cut -d'"' -f2)
if [ "$VERSION_FILE" != "$VERSION" ]; then
    echo -e "${RED}❌ Error: Version in __version__.py is $VERSION_FILE, expected $VERSION${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Version file updated: $VERSION${NC}"

# Check pyproject.toml version
PYPROJECT_VERSION=$(grep "^version = " pyproject.toml | cut -d'"' -f2)
if [ "$PYPROJECT_VERSION" != "$VERSION" ]; then
    echo -e "${RED}❌ Error: Version in pyproject.toml is $PYPROJECT_VERSION, expected $VERSION${NC}"
    exit 1
fi
echo -e "${GREEN}✅ pyproject.toml version updated: $VERSION${NC}"

# Check if git is clean
if [ -n "$(git status --porcelain)" ]; then
    echo -e "${YELLOW}⚠️  Warning: You have uncommitted changes${NC}"
    echo "Please commit or stash them before releasing."
    git status --short
    read -p "Continue anyway? (y/N) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo -e "${GREEN}✅ Git working directory is clean${NC}"
fi

echo ""
echo "📦 Step 2: Clean Previous Builds"
echo "--------------------------------"

echo "Removing old build artifacts..."
rm -rf dist/
rm -rf build/
rm -rf *.egg-info
echo -e "${GREEN}✅ Build artifacts cleaned${NC}"

echo ""
echo "🔨 Step 3: Build Package"
echo "------------------------"

echo "Building with poetry..."
poetry build

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Build successful${NC}"
    echo "Build artifacts:"
    ls -lh dist/
else
    echo -e "${RED}❌ Build failed${NC}"
    exit 1
fi

echo ""
echo "🧪 Step 4: Local Installation Test"
echo "----------------------------------"

echo "Creating test environment..."
python -m venv test_env

# Activate virtual environment
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source test_env/Scripts/activate
else
    source test_env/bin/activate
fi

echo "Installing built package..."
pip install dist/keystone_ai-${VERSION}-py3-none-any.whl

echo "Verifying installation..."
INSTALLED_VERSION=$(python -c "import nexusai; print(nexusai.__version__)")

if [ "$INSTALLED_VERSION" == "$VERSION" ]; then
    echo -e "${GREEN}✅ Installation successful: v$INSTALLED_VERSION${NC}"
else
    echo -e "${RED}❌ Version mismatch: installed $INSTALLED_VERSION, expected $VERSION${NC}"
    deactivate
    rm -rf test_env
    exit 1
fi

# Test basic import
python -c "from nexusai import NexusAIClient; print('Import test passed')" || {
    echo -e "${RED}❌ Import test failed${NC}"
    deactivate
    rm -rf test_env
    exit 1
}
echo -e "${GREEN}✅ Import test passed${NC}"

# Cleanup
deactivate
rm -rf test_env
echo -e "${GREEN}✅ Local test environment cleaned${NC}"

echo ""
echo "🎯 Step 5: Ready for PyPI"
echo "-------------------------"

echo -e "${YELLOW}⚠️  Manual steps required:${NC}"
echo ""
echo "1. Test PyPI (Optional but recommended):"
echo "   poetry config repositories.testpypi https://test.pypi.org/legacy/"
echo "   poetry publish -r testpypi"
echo ""
echo "2. Production PyPI:"
echo "   poetry publish"
echo ""
echo "3. Create Git Tag:"
echo "   git tag -a v${VERSION} -m 'Release v${VERSION}'"
echo "   git push origin v${VERSION}"
echo ""
echo "4. Create GitHub Release:"
echo "   https://github.com/aidrshao/nexus-ai-sdk/releases/new"
echo "   - Tag: v${VERSION}"
echo "   - Title: v${VERSION} - Documentation Enhancement Release"
echo "   - Description: Copy from RELEASE_v${VERSION}.md"
echo "   - Attach: dist/*.whl and dist/*.tar.gz"
echo ""

read -p "Do you want to publish to PyPI now? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo "📤 Publishing to PyPI..."
    poetry publish

    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✅ Successfully published to PyPI!${NC}"
        echo ""
        echo "🎉 Release v${VERSION} is now live!"
        echo ""
        echo "Next steps:"
        echo "1. Create git tag: git tag -a v${VERSION} -m 'Release v${VERSION}'"
        echo "2. Push tag: git push origin v${VERSION}"
        echo "3. Create GitHub Release"
        echo "4. Notify teams"
    else
        echo -e "${RED}❌ PyPI publish failed${NC}"
        exit 1
    fi
else
    echo ""
    echo "ℹ️  Skipping PyPI publish"
    echo "You can publish later with: poetry publish"
fi

echo ""
echo "=================================="
echo "🎊 Release preparation complete!"
echo "=================================="
echo ""
echo "📋 Checklist:"
echo "  [x] Version files updated"
echo "  [x] Package built"
echo "  [x] Local tests passed"
echo "  [ ] Published to PyPI (manual step)"
echo "  [ ] Git tag created (manual step)"
echo "  [ ] GitHub Release created (manual step)"
echo ""
echo "See RELEASE_CHECKLIST_v${VERSION}.md for complete steps."
