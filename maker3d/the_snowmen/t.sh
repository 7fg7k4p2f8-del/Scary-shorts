python3 test.py "$@" 2>&1 | grep -vE "WARN|Saved"; python3 sheet.py "$@"
