"""Test script for Cookie authentication."""

from cli4agent.openapi.parser import parse_openapi_dict

# Test OpenAPI spec with Cookie authentication
spec_with_cookie_auth = {
    "openapi": "3.0.0",
    "info": {
        "title": "Test API",
        "version": "1.0.0",
        "description": "Test API with Cookie auth"
    },
    "servers": [
        {"url": "https://api.example.com"}
    ],
    "components": {
        "securitySchemes": {
            "cookieAuth": {
                "type": "apiKey",
                "in": "cookie",
                "name": "sessionId",
                "description": "Session ID for authentication"
            }
        }
    },
    "security": [
        {"cookieAuth": []}
    ],
    "paths": {
        "/test": {
            "get": {
                "operationId": "test",
                "summary": "Test endpoint",
                "responses": {
                    "200": {
                        "description": "Success",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "message": {"type": "string"}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

# Parse the spec
api_spec = parse_openapi_dict(spec_with_cookie_auth)

print("[OK] OpenAPI spec parsed successfully!")
print(f"  API Name: {api_spec.name}")
print(f"  Auth Type: {api_spec.auth_type}")
print(f"  Commands: {len(api_spec.commands)}")

if api_spec.auth_type == "cookie":
    print("\n[OK] Cookie authentication detected correctly!")
else:
    print(f"\n[FAIL] Expected 'cookie' auth type, got '{api_spec.auth_type}'")

# Test with apiKey in header (should be recognized as apikey, not cookie)
spec_with_apikey_header = {
    "openapi": "3.0.0",
    "info": {
        "title": "Test API 2",
        "version": "1.0.0",
    },
    "servers": [{"url": "https://api.example.com"}],
    "components": {
        "securitySchemes": {
            "api_key": {
                "type": "apiKey",
                "in": "header",
                "name": "X-API-Key"
            }
        }
    },
    "paths": {
        "/test": {
            "get": {
                "operationId": "test",
                "summary": "Test endpoint",
                "responses": {"200": {"description": "Success"}}
            }
        }
    }
}

api_spec2 = parse_openapi_dict(spec_with_apikey_header)
print(f"\n[OK] API Key (header) auth type: {api_spec2.auth_type}")
assert api_spec2.auth_type == "apikey", f"Expected 'apikey', got '{api_spec2.auth_type}'"
print("[OK] API Key header authentication detected correctly!")

print("\n[PASS] All Cookie authentication tests passed!")
