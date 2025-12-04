"""
Quick test to verify the Blender server is working
Run this while the server is running to test the connection
"""

import requests
import json
import sys

SERVER_URL = 'http://localhost:8765'

def test_server():
    """Test if server is responding"""
    print("Testing Blender server connection...")
    print(f"Server URL: {SERVER_URL}")
    print()
    
    # Test OPTIONS (CORS preflight)
    try:
        response = requests.options(SERVER_URL, timeout=10)
        if response.status_code == 200:
            print("✅ Server is responding")
        else:
            print(f"⚠️  Server returned status: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server")
        print("   Make sure blender-server.py is running!")
        print("   Check that port 8765 is not blocked by firewall")
        return False
    except requests.exceptions.Timeout:
        print("⚠️  OPTIONS request timed out")
        print("   Server might be busy or not responding to OPTIONS")
        print("   This might be OK - trying POST request instead...")
        # Continue to POST test even if OPTIONS fails
    except Exception as e:
        print(f"⚠️  OPTIONS test error: {e}")
        print("   Continuing to POST test...")
    
    # Test GET first (health check)
    print("\nTesting server health check...")
    try:
        response = requests.get(SERVER_URL, timeout=5)
        if response.status_code == 200:
            print("✅ Server health check passed")
            data = response.json()
            print(f"   Blender file: {data.get('blender_file', 'N/A')}")
        else:
            print(f"⚠️  Health check returned: {response.status_code}")
    except Exception as e:
        print(f"⚠️  Health check failed: {e}")
        print("   (This is OK, continuing with POST test...)")
    
    # Test POST with sample parameters
    print("\nTesting geometry regeneration...")
    print("   This may take 30-60 seconds (Blender needs to regenerate geometry)...")
    test_params = {
        'Width': 2.0,
        'Height': 2.0,
        'Depth': 2.0,
        'X': 0.0,
        'Y': 0.0,
        'Z': 0.0,
        'Integer': 0,
        'Boolean': False,
        'Menu': 0
    }
    
    try:
        response = requests.post(
            SERVER_URL,
            json={'params': test_params},
            timeout=90  # Increased timeout - geometry regeneration can take time
        )
        
        if response.status_code == 200:
            print("✅ Geometry regeneration successful!")
            print(f"   Received GLB file ({len(response.content)} bytes)")
            return True
        else:
            print(f"❌ Server returned error: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error message: {error_data.get('error', 'Unknown error')}")
            except:
                print(f"   Response: {response.text[:200]}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out (geometry regeneration took too long)")
        print("   This might be normal for complex geometry nodes")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("Blender Server Connection Test")
    print("=" * 60)
    print()
    
    success = test_server()
    
    print()
    print("=" * 60)
    if success:
        print("✅ Server is working! You can use it with Three.js.")
    else:
        print("❌ Server test failed. Check the server console for errors.")
    print("=" * 60)
    
    sys.exit(0 if success else 1)

