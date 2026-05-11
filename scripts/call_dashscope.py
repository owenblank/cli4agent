#!/usr/bin/env python3
"""
Direct Python script to call DashScope API with authentication
"""

import sys
import json
import urllib.request
import urllib.error

def call_dashscope_api(api_token, messages, model="qwen-max"):
    """Call DashScope Chat API directly"""

    url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"

    # Prepare request
    data = {
        "model": model,
        "messages": messages
    }

    # Create request with authentication
    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode('utf-8'),
        method='POST',
        headers={
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_token}',
            'Accept': 'application/json'
        }
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result

    except urllib.error.HTTPError as e:
        error_msg = f"HTTP {e.code}"
        try:
            error_data = json.loads(e.read().decode('utf-8'))
            error_msg += f": {error_data.get('message', e.reason)}"
        except:
            error_msg += f": {e.reason}"
        return {"error": error_msg}
    except Exception as e:
        return {"error": str(e)}

def main():
    """Main function"""
    print("DashScope API Direct Call Test")
    print("=" * 50)

    # API token
    api_token = "sk-c9de09c400cf4dcfbc9dab32ff57e038"

    # Test message
    messages = [
        {
            "role": "user",
            "content": "你好，请介绍一下自己"
        }
    ]

    print("\nCalling API...")
    print(f"Model: qwen-max")
    print(f"Message: {messages[0]['content']}")

    # Call API
    result = call_dashscope_api(api_token, messages)

    # Display result
    print("\n" + "=" * 50)
    print("Result:")
    print(json.dumps(result, indent=2, ensure_ascii=False))

    # Check if successful
    if "error" in result:
        print(f"\n[ERROR] {result['error']}")
        return 1
    elif "choices" in result and len(result["choices"]) > 0:
        message = result["choices"][0]["message"]["content"]
        print(f"\n[SUCCESS] AI Response:")
        print(message)
        return 0
    else:
        print("\n[WARNING] Unexpected response format")
        return 1

if __name__ == "__main__":
    sys.exit(main())
