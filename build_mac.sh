#!/bin/bash
# build_mac.sh - Fixed version

echo "🔨 Building Password Manager for macOS..."

# Clean previous builds
rm -rf build dist __pycache__ "Password Manager.spec"

# Determine your Mac's architecture
ARCH=$(uname -m)
if [ "$ARCH" = "x86_64" ]; then
    TARGET_ARCH="x86_64"
    echo "📱 Building for Intel Mac (x86_64)"
elif [ "$ARCH" = "arm64" ]; then
    TARGET_ARCH="arm64"
    echo "📱 Building for Apple Silicon Mac (arm64)"
else
    TARGET_ARCH="x86_64"  # Default to Intel
    echo "📱 Building for x86_64 (default)"
fi

# Build the app with correct options
pyinstaller --windowed \
            --name="PasswordManager" \
            --target-arch="$TARGET_ARCH" \
            --clean \
            --noconsole \
            --hidden-import='cryptography' \
            --hidden-import='PyQt6.QtCore' \
            --hidden-import='PyQt6.QtGui' \
            --hidden-import='PyQt6.QtWidgets' \
            main_pyqt.py

# Check if build succeeded
if [ -d "dist/PasswordManager.app" ]; then
    echo "✅ SUCCESS! App built: dist/PasswordManager.app"
    echo "🚀 To run: open dist/PasswordManager.app"
    
    # Test it automatically
    echo "🎯 Testing the app..."
    open "dist/PasswordManager.app"
else
    echo "❌ Build failed. App not found in dist/"
    echo "💡 Check build/PasswordManager/warn-PasswordManager.txt for errors"
fi