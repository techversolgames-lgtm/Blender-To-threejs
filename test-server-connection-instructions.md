# Testing Server Connection

## Install Python requests (if needed)

The test script uses Python's `requests` library. Install it if you don't have it:

```bash
pip install requests
```

Or if that doesn't work:

```bash
python -m pip install requests
```

## Run the Test

While your server is running (in one terminal), open a **new terminal** and run:

```bash
python test-server-connection.py
```

This will:
- ✅ Test if server is responding
- ✅ Test if geometry regeneration works
- ✅ Verify the connection is ready for Three.js

## Alternative: Manual Test

If you don't want to install requests, you can test manually:

1. Open browser
2. Go to: http://localhost:8765
3. You should see an error (that's OK - it means server is running)
4. The real test is when Three.js connects




