# Implementation Summary: Unified Named Parameters and Body Parameter Expansion

## Overview

This implementation unifies all CLI parameters to use named arguments (e.g., `--param value`) and expands request body properties into individual parameters with dot notation for nested properties.

## Key Changes

### 1. All Parameters Now Use Named Arguments

**Before:**
```bash
# Path parameters used positional arguments
cli get-pet-by-id 123

# Query and body used named arguments
cli list-pets --limit 10
```

**After:**
```bash
# All parameters use named arguments
cli get-pet-by-id --petId 123
cli list-pets --limit 10
cli update-user --userId 123 --name "John"
```

### 2. Request Body Parameters Are Expanded

**Before:**
```bash
# Only --data parameter available
cli create-user --data '{"name": "John", "email": "john@example.com"}'
```

**After:**
```bash
# Expanded parameters (preferred)
cli create-user --name "John" --email "john@example.com"

# Or use --raw-data for complete JSON
cli create-user --raw-data '{"name": "John", "email": "john@example.com"}'
```

### 3. Nested Properties Use Dot Notation

**Before:**
```bash
# Had to use complete JSON for nested objects
cli create-user --data '{"user": {"name": "John"}, "address": {"city": "NYC"}}'
```

**After:**
```bash
# Use dot notation for nested properties
cli create-user --user.name "John" --address.city "NYC"

# Generated variable names use underscores
cli create-user --user_name "John" --address_city "NYC"
```

### 4. Array Parameters Support Multiple Values

**Before:**
```bash
# Had to use JSON array
cli add-pet --data '{"tags": ["tag1", "tag2", "tag3"]}'
```

**After:**
```bash
# Use append action (repeat the parameter)
cli add-pet --tags "tag1" --tags "tag2" --tags "tag3"

# Or use --raw-data
cli add-pet --raw-data '{"tags": ["tag1", "tag2", "tag3"]}'
```

## Implementation Details

### Files Modified

1. **src/cli4agent/model/command.py**
   - Added `json_path` field to `Parameter` for nested properties
   - Added `is_array` field for array parameters

2. **src/cli4agent/openapi/parser.py**
   - Added `_expand_schema_properties()` function to recursively flatten nested schemas
   - Modified request body parsing to expand properties
   - Renamed `--data` to `--raw-data` to avoid conflicts

3. **src/cli4agent/generator/openapi_generator.py**
   - Removed positional argument handling for path parameters
   - Updated `_generate_subparser()` to generate named arguments for all parameters
   - Updated `_generate_command_function()` to handle expanded body parameters
   - Added array parameter support with `action="append"`

4. **src/cli4agent/generator/templates.py**
   - Added `build_nested_data()` function to reconstruct nested JSON from flattened parameters
   - Updated `UTILS_TEMPLATE` to include the new function

5. **src/cli4agent/generator/utils.py** (new)
   - Created shared utility module for `build_nested_data()` function

## Usage Examples

### Example 1: Simple Path Parameter

```bash
# OpenAPI spec:
# /pets/{petId}:
#   get:
#     parameters:
#       - name: petId
#         in: path

# Generated usage:
petstore-cli get-pet-by-id --petId 123
```

### Example 2: Mixed Parameters

```bash
# OpenAPI spec:
# /users/{userId}:
#   put:
#     parameters:
#       - name: userId (path)
#       - name: verbose (query)
#     requestBody:
#       properties:
#         name: string

# Generated usage:
cli update-user \
  --userId "123" \
  --verbose \
  --name "John"
```

### Example 3: Nested Body Properties

```bash
# OpenAPI spec:
# /users:
#   post:
#     requestBody:
#       properties:
#         user:
#           type: object
#           properties:
#             name: string
#             email: string
#         address:
#           type: object
#           properties:
#             street: string
#             city: string

# Generated usage:
cli create-user \
  --user_name "John" \
  --user_email "john@example.com" \
  --address_street "123 Main St" \
  --address_city "NYC"
```

### Example 4: Array Parameters

```bash
# OpenAPI spec:
# /pets:
#   post:
#     requestBody:
#       properties:
#         tags:
#           type: array
#           items: string

# Generated usage:
cli add-pet --name "Fluffy" --tags "dog" --tags "friendly" --tags "small"
```

### Example 5: Using --raw-data

```bash
# For complex nested structures or when you prefer JSON
cli create-user --raw-data '{"user": {"name": "John"}, "tags": ["tag1", "tag2"]}'

# Expanded parameters take precedence over --raw-data
cli create-user \
  --user_name "Jane" \
  --raw-data '{"user": {"name": "John"}}'
# Result: {"user": {"name": "Jane"}}  (expanded param wins)
```

## Testing

All tests pass (60/60):
- Unit tests for schema expansion
- Unit tests for nested data building
- Integration tests for CLI generation
- End-to-end tests for all parameter types

Run tests:
```bash
uv run pytest tests/ -v
```

## Breaking Changes

**This is a breaking change** for existing CLI scripts generated by cli4agent:

1. Path parameters now require named arguments: `--id` instead of positional `123`
2. The `--data` parameter has been renamed to `--raw-data`
3. Generated CLI structure may differ slightly

**Migration path:**
- Regenerate CLIs from OpenAPI specs
- Update existing scripts to use named arguments
- Use `--raw-data` as a drop-in replacement for `--data`

## Future Enhancements

Potential improvements for future versions:

1. Support for objects in arrays: `--users '{"name": "John"}' --users '{"name": "Jane"}'`
2. Array index syntax: `--tags[0] "tag1" --tags[1] "tag2"` (optional, current append action is sufficient)
3. Complex validation based on JSON schema
4. Bash/zsh completion scripts for generated CLIs
5. Automatic documentation generation from parameter descriptions
