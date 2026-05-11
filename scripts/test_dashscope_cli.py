#!/usr/bin/env python3
"""
Test script for DashScope CLI with authentication
"""

import subprocess
import sys
import json
import tempfile
from pathlib import Path

def create_request_file():
    """Create a JSON request file"""
    request_data = {
        "model": "qwen-max",
        "messages": [
            {
                "role": "user",
                "content": "你好，请介绍一下自己"
            }
        ]
    }

    # Create temp file
    temp_file = Path("test_request.json")
    with open(temp_file, 'w', encoding='utf-8') as f:
        json.dump(request_data, f, ensure_ascii=False, indent=2)

    print(f"Created request file: {temp_file.absolute()}")
    print(f"Content:\n{json.dumps(request_data, indent=2, ensure_ascii=False)}")
    return temp_file

def run_cli_with_file(api_token, request_file):
    """Run CLI using a request file"""
    cmd = [
        "petstore_ai_chat_api-cli",
        "create-chat-completion",
        "--auth-token", api_token,
        "--raw-data", str(request_file),
        "-o", "pretty"
    ]

    print(f"\nRunning command:")
    print(f"{' '.join(cmd)}")

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30
        )

        print(f"\n=== STDOUT ===")
        print(result.stdout)
        if result.stderr:
            print(f"\n=== STDERR ===")
            print(result.stderr)
        print(f"\n=== Return Code: {result.returncode} ===")

        return result.returncode == 0

    except subprocess.TimeoutExpired:
        print("Command timed out")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    """Main function"""
    print("DashScope CLI Test with Authentication")
    print("="*50)

    # Get API token
    api_token = "sk-c9de09c400cf4dcfbc9dab32ff57e038"

    # Create request file
    print("\n1. Creating request file...")
    request_file = create_request_file()

    # Run CLI
    print("\n2. Running CLI with file-based request...")
    success = run_cli_with_file(api_token, request_file)

    if success:
        print("\n✓ Test completed successfully!")
    else:
        print("\n✗ Test failed!")

    # Cleanup
    if request_file.exists():
        request_file.unlink()
        print(f"\nCleaned up: {request_file}")

    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
