# PyTorch DLL Issue on Windows - Solutions

## Problem
```
OSError: [WinError 1114] A dynamic link library (DLL) initialization routine failed.
Error loading "torch\lib\c10.dll"
```

This is a common issue with PyTorch on Windows related to missing Visual C++ redistributables.

## Solutions (Try in order)

### Solution 1: Install Visual C++ Redistributables (RECOMMENDED)
1. Download and install: **Microsoft Visual C++ Redistributable**
   - Direct link: https://aka.ms/vs/17/release/vc_redist.x64.exe
   - Or search for "Visual C++ Redistributable latest"

2. After installation, restart your terminal and run:
```powershell
python app.py
```

### Solution 2: Reinstall PyTorch
```powershell
pip uninstall torch
pip install torch --index-url https://download.pytorch.org/whl/cpu
```

### Solution 3: Use CPU-only PyTorch (lighter version)
```powershell
pip uninstall torch transformers sentence-transformers
pip install torch --extra-index-url https://download.pytorch.org/whl/cpu
pip install transformers sentence-transformers
```

### Solution 4: Run WITHOUT RAG feature (Quick Start)
The application can run in a limited mode without the RAG chatbot:

```powershell
python app_no_rag.py
```

This will run:
- ✓ News Risk Analyzer (Feature 1)
- ✓ Financial Data Predictor (Feature 2)
- ✗ RAG Chatbot (Feature 3) - disabled

## Verification
After applying a solution, test with:
```powershell
python test_imports.py
```

All items should show ✓ instead of ✗

## Alternative: Use Docker
If DLL issues persist, use Docker:
```powershell
docker build -t financial-risk-app .
docker run -p 8000:8000 financial-risk-app
```

## Most Common Fix
**90% of cases**: Installing Visual C++ Redistributable solves this issue.
Download: https://aka.ms/vs/17/release/vc_redist.x64.exe
