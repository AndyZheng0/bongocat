#!/usr/bin/env python3
"""
Build script for creating a standalone exe using PyInstaller
Run: python build.py
"""

import PyInstaller.__main__
import os
import shutil

script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)

# Clean old build files
for folder in ['dist', 'build']:
    if os.path.exists(folder):
        shutil.rmtree(folder)

PyInstaller.__main__.run([
    'main.py',
    '--onefile',
    '--windowed',
    f'--add-data={os.path.join(script_dir, "assets")}:assets',
    '--name=BongoCat',
    '--distpath=dist',
    '--workpath=build',
    '--specpath=build',
])

print("\n✅ Build complete! Find your exe in the 'dist' folder.")
