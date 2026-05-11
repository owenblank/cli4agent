"""OpenAPI schema parser.

Parses OpenAPI (Swagger) specifications into the unified APISpec model.
Supports both YAML and JSON formats.
"""

import json
from pathlib import Path
from typing import Any

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

from cli4agent.exceptions import ParseError
from cli4agent.model.command import Command, Parameter
from cli4agent.model.spec import APISpec
from cli4agent.utils.naming import make_command_name
from cli4agent.utils.types import get_python_type, is_optional_type


# Backward compatibility alias
OpenAPIError = ParseError


def load_openapi_spec(path: str) -> dict[str, Any]:
    """Load OpenAPI specification from file.

    Args:
        path: Path to OpenAPI spec file (JSON or YAML)

    Returns:
        OpenAPI spec as dict

    Raises:
        ParseError: If file cannot be loaded
    """
    file_path = Path(path)

    if not file_path.exists():
        raise ParseError(f"File not found: {path}")

    # Try multiple encodings to handle different file formats
    encodings = ["utf-8", "gbk", "gb2312", "gb18030", "latin-1", "iso-8859-1", "cp1252"]
    content = None
    last_error = None

    for encoding in encodings:
        try:
            content = file_path.read_text(encoding=encoding)
            break
        except UnicodeDecodeError as e:
            last_error = e
            continue

    if content is None:
        raise ParseError(
            f"Failed to decode file with any of these encodings: {', '.join(encodings)}. "
            f"Last error: {last_error}. "
            f"Please ensure the file is saved in UTF-8 encoding."
        )

    # Try JSON first
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass

    # Try YAML
    if not HAS_YAML:
        raise ParseError(
            "YAML support requires 'PyYAML' package. "
            "Install it with: pip install PyYAML"
        )

    try:
        return yaml.safe_load(content)
    except yaml.YAMLError as e:
        raise ParseError(f"Failed to parse YAML: {e}")


def parse_openapi_type(schema: dict[str, Any]) -> tuple[str, bool]:
    """Parse OpenAPI schema type.

    Args:
        schema: OpenAPI schema object

    Returns:
        Tuple of (python_type, is_optional)
    """
    json_type = schema.get("type", "string")

    # Handle array of types (OpenAPI 3.1)
    if isinstance(json_type, list):
        for t in json_type:
            if t != "null":
                return get_python_type(t), True
        return "str", True

    # Single type with format
    python_type = get_python_type(json_type, schema.get("format"))
    is_optional = is_optional_type(schema)

    return python_type, is_optional


def _expand_schema_properties(
    schema: dict[str, Any],
    prefix: str = "",
    required: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Recursively expand JSON schema properties into a flat list.

    This function traverses nested object schemas and creates a flat list
    of properties with dot-notation paths (e.g., "user.name", "user.email").

    Args:
        schema: JSON schema object
        prefix: Current property path prefix (for nested properties)
        required: List of required field names (extracted from schema if not provided)

    Returns:
        Flattened list of property dictionaries, each containing:
        - name: Property name (with dot notation for nested)
        - schema: Property schema
        - required: Whether property is required
        - json_path: Full JSON path (e.g., "user.name")
        - is_array: Whether property is an array type
    """
    properties = schema.get("properties", {})
    # If required not provided, extract from schema
    if required is None:
        required_fields = schema.get("required", [])
    else:
        required_fields = required
    expanded = []

    for prop_name, prop_schema in properties.items():
        # Build dot-separated path
        json_path = f"{prefix}.{prop_name}" if prefix else prop_name

        prop_type = prop_schema.get("type", "string")
        is_required = prop_name in required_fields

        # Handle array of objects (not supported for expansion)
        if prop_type == "array":
            items_schema = prop_schema.get("items", {})
            items_type = items_schema.get("type", "string")

            # Only expand simple arrays (strings, numbers, etc.)
            # Arrays of objects are handled as raw JSON
            if items_type not in ("object",):
                expanded.append({
                    "name": json_path,
                    "schema": prop_schema,
                    "required": is_required,
                    "json_path": json_path,
                    "is_array": True,
                })
            else:
                # Array of objects - include as single parameter
                expanded.append({
                    "name": json_path,
                    "schema": prop_schema,
                    "required": is_required,
                    "json_path": json_path,
                    "is_array": False,
                })
        # Handle nested objects - recursively expand
        elif prop_type == "object" and "properties" in prop_schema:
            nested_required = prop_schema.get("required", [])
            nested_props = _expand_schema_properties(
                prop_schema, json_path, nested_required
            )
            expanded.extend(nested_props)
        else:
            # Base type - add to list
            expanded.append({
                "name": json_path,
                "schema": prop_schema,
                "required": is_required,
                "json_path": json_path,
                "is_array": False,
            })

    return expanded


def _check_parameter_conflicts(
    operation_id: str,
    method: str,
    path: str,
    parameters: list[Parameter],
) -> None:
    """Check for parameter name conflicts in an operation.

    This function detects when multiple parameters (path, query, body, etc.)
    have the same name, which would cause argparse conflicts in the generated CLI.

    Args:
        operation_id: The operation ID from the OpenAPI spec
        method: HTTP method (e.g., "get", "post")
        path: URL path
        parameters: List of parsed parameters

    Raises:
        ParseError: If parameter name conflicts are detected

    Example:
        >>> params = [
        ...     Parameter(name="id", param_type="path", ...),
        ...     Parameter(name="id", param_type="body", ...)
        ... ]
        >>> _check_parameter_conflicts("update-user", "PUT", "/users/{id}", params)
        ParseError: Parameter name conflict in operation 'update-user'...
    """
    # Track parameter names and their definitions
    param_definitions = {}  # name -> list of (param_type, description)

    for param in parameters:
        if param.name not in param_definitions:
            param_definitions[param.name] = []

        # Build a readable description of where this parameter comes from
        if param.param_type == "body":
            if param.json_path:
                location = f"request body property '{param.json_path}'"
            else:
                location = "request body (raw)"
        elif param.param_type == "path":
            location = f"path parameter (used in URL path)"
        elif param.param_type == "query":
            location = f"query parameter"
        elif param.param_type == "header":
            location = f"header parameter"
        else:
            location = f"{param.param_type} parameter"

        param_definitions[param.name].append((param.param_type, location))

    # Check for conflicts
    conflicts = [
        (name, definitions)
        for name, definitions in param_definitions.items()
        if len(definitions) > 1
    ]

    if conflicts:
        # Build detailed error message
        conflict_details = []
        for param_name, definitions in conflicts:
            conflict_details.append(f"\n  Parameter '{param_name}' is defined multiple times:")
            for param_type, location in definitions:
                conflict_details.append(f"    - {location}")

        error_message = (
            f"Parameter name conflict in operation '{operation_id}' ({method.upper()} {path}):\n"
            f"{''.join(conflict_details)}\n"
            f"\n"
            f"This conflict would cause argparse errors in the generated CLI code.\n"
            f"Please rename the conflicting parameters in your OpenAPI spec file.\n"
            f"\n"
            f"Suggested fixes:\n"
            f"  1. For path parameters: Rename the placeholder in the URL path.\n"
            f"     Example: Change '/users/{{name}}' to '/users/{{user_name}}'\n"
            f"     This does NOT affect the API functionality.\n"
            f"\n"
            f"  2. For body parameters: Rename the property in the schema.\n"
            f"     Example: In requestBody.schema.properties, rename 'name' to 'new_name'\n"
            f"\n"
            f"  3. Use more specific names that reflect the parameter's purpose.\n"
            f"     Example: Use 'old_name' for path and 'new_name' for body when renaming."
        )

        raise ParseError(error_message)


def parse_openapi_parameter(param_def: dict[str, Any], required: bool = False) -> Parameter:
    """Parse OpenAPI parameter definition.

    Args:
        param_def: OpenAPI parameter object
        required: Whether parameter is required (for path params)

    Returns:
        Parameter object
    """
    name = param_def.get("name", "")
    param_in = param_def.get("in", "query")
    schema = param_def.get("schema", {})

    python_type, is_optional = parse_openapi_type(schema)

    # Path parameters are always required
    if param_in == "path":
        is_required = True
    else:
        is_required = param_def.get("required", False) and not is_optional

    return Parameter(
        name=name,
        type=python_type,
        json_type=schema.get("type", "string"),
        required=is_required,
        default=schema.get("default"),
        description=param_def.get("description", ""),
        param_type=param_in,  # path, query, header, cookie
        format=schema.get("format"),
        enum=schema.get("enum"),
    )


def parse_openapi_operation(
    path: str,
    method: str,
    operation: dict[str, Any],
    components: dict[str, Any],
) -> Command:
    """Parse OpenAPI operation into Command.

    Args:
        path: URL path (e.g., "/pets/{petId}")
        method: HTTP method (e.g., "get", "post")
        operation: OpenAPI operation object
        components: OpenAPI components/schemas

    Returns:
        Command object
    """
    description = operation.get("description") or operation.get("summary", "")

    # Generate command name from operation ID or path
    if "operationId" in operation:
        # Use explicit operationId from spec
        operation_id = operation["operationId"]
        cmd_name = make_command_name(operation_id)
    else:
        # Generate from path and method
        # e.g., GET /pets/{petId} -> get-pet
        # e.g., GET /weather/now -> get-weather-now

        path_part = path.strip("/").replace("/", "-")
        path_part = path_part.replace("{", "").replace("}", "")
        cmd_name = f"{method}-{path_part}"
        cmd_name = make_command_name(cmd_name)
        operation_id = cmd_name

    # Parse parameters
    parameters = []

    # Path, query, header parameters
    for param_def in operation.get("parameters", []):
        # Resolve $ref if present
        if "$ref" in param_def:
            ref_path = param_def["$ref"]
            # e.g., "#/components/parameters/limitParam"
            parts = ref_path.split("/")
            param_name = parts[-1]
            param_def = components.get("parameters", {}).get(param_name, param_def)

        param = parse_openapi_parameter(param_def)
        parameters.append(param)

    # Request body
    body_schema = None
    request_body = operation.get("requestBody")
    if request_body:
        # Resolve $ref if present
        if "$ref" in request_body:
            ref_path = request_body["$ref"]
            parts = ref_path.split("/")
            body_name = parts[-1]
            request_body = components.get("requestBodies", {}).get(body_name, request_body)

        # Get content schema (usually application/json)
        content = request_body.get("content", {})
        json_content = content.get("application/json", {})
        body_schema = json_content.get("schema", {})

    # Add request body as special parameter if present
    has_body = body_schema is not None
    body_type = None

    if has_body:
        body_python_type, _ = parse_openapi_type(body_schema)
        body_type = body_python_type

        # Add raw-data parameter for passing complete JSON
        parameters.append(
            Parameter(
                name="raw-data",
                type=body_type,
                json_type=body_schema.get("type", "object"),
                required=False,
                description="Request body as raw JSON string or file path",
                param_type="body",
            )
        )

        # Expand schema properties for object types
        if body_schema.get("type") == "object" and "properties" in body_schema:
            required_fields = body_schema.get("required", [])
            expanded_props = _expand_schema_properties(body_schema, "", required_fields)

            for prop in expanded_props:
                prop_schema = prop["schema"]
                prop_type, _ = parse_openapi_type(prop_schema)

                # Build parameter name from json_path (replace dots with underscores for var name)
                json_path = prop["json_path"]
                var_name = json_path.replace(".", "_")

                parameters.append(
                    Parameter(
                        name=var_name,
                        type=prop_type,
                        json_type=prop_schema.get("type", "string"),
                        required=prop["required"],
                        default=prop_schema.get("default"),
                        description=f"Request body property: {json_path}",
                        param_type="body",
                        format=prop_schema.get("format"),
                        enum=prop_schema.get("enum"),
                        json_path=json_path,
                        is_array=prop["is_array"],
                    )
                )

    # Get tags for grouping
    tags = operation.get("tags", [])
    group = tags[0] if tags else None

    # Check for parameter name conflicts before creating Command
    _check_parameter_conflicts(operation_id, method, path, parameters)

    return Command(
        name=cmd_name,
        description=description,
        parameters=parameters,
        group=group,
        original_name=operation_id,
        has_body=has_body,
        body_type=body_type,
        method=method.upper(),
        path=path,
    )


def parse_openapi_spec(spec_path: str) -> APISpec:
    """Parse OpenAPI specification file into APISpec.

    Args:
        spec_path: Path to OpenAPI spec file (JSON or YAML)

    Returns:
        APISpec object

    Raises:
        ParseError: If spec cannot be parsed
    """
    spec = load_openapi_spec(spec_path)

    # Get OpenAPI version
    openapi_version = spec.get("openapi") or spec.get("swagger", "2.0")

    # Get base URL
    servers = spec.get("servers", [])
    if servers:
        base_url = servers[0].get("url", "/")
    elif "host" in spec:
        # Swagger 2.0
        scheme = spec.get("schemes", ["http"])[0]
        host = spec.get("host", "localhost")
        base_path = spec.get("basePath", "")
        base_url = f"{scheme}://{host}{base_path}"
    else:
        base_url = "/"

    # Get info
    info = spec.get("info", {})
    title = info.get("title", "API")
    version = info.get("version", "1.0.0")
    description = info.get("description", "")

    # Generate CLI name from title
    from cli4agent.utils.naming import make_valid_identifier, to_snake_case

    cli_name = make_valid_identifier(to_snake_case(title)) + "-cli"

    # Get components/schemas
    components = spec.get("components", {})
    if "definitions" in spec:  # Swagger 2.0
        components["schemas"] = spec.get("definitions", {})

    # Parse paths
    paths = spec.get("paths", {})
    commands = []

    for path, path_item in paths.items():
        for method, operation in path_item.items():
            if method.lower() in ["get", "post", "put", "delete", "patch", "options", "head"]:
                try:
                    cmd = parse_openapi_operation(path, method, operation, components)
                    commands.append(cmd)
                except ParseError as e:
                    # Re-raise ParseError (parameter conflicts, etc.) - these are user errors that need fixing
                    raise
                except Exception as e:
                    # Skip other invalid operations but continue parsing
                    import warnings

                    warnings.warn(f"Failed to parse {method.upper()} {path}: {e}")

    # Detect auth type
    security_schemes = components.get("securitySchemes", {})
    auth_type = "none"

    for scheme_name, scheme_def in security_schemes.items():
        scheme_type = scheme_def.get("type", "")
        if scheme_type == "http":
            if scheme_def.get("scheme") == "bearer":
                auth_type = "bearer"
            elif scheme_def.get("scheme") == "basic":
                auth_type = "basic"
        elif scheme_type == "apiKey":
            # Check if this is a cookie-based auth
            if "cookie" in scheme_name.lower() or \
               scheme_def.get("name", "").lower() == "cookie" or \
               scheme_def.get("in", "").lower() == "cookie":
                auth_type = "cookie"
            else:
                auth_type = "apikey"
        elif scheme_type == "oauth2":
            auth_type = "bearer"  # Treat OAuth2 as bearer

        # Use first auth scheme found
        break

    # Check for global security requirement
    global_security = spec.get("security", [])
    if not global_security and auth_type != "none":
        # If auth schemes defined but no global security, require auth
        pass
    elif not global_security:
        auth_type = "none"

    return APISpec(
        name=cli_name,
        description=description,
        version=version,
        base_url=base_url,
        source_type="openapi",
        commands=commands,
        auth_type=auth_type,
        metadata={
            "openapi_version": openapi_version,
            "info": info,
            "spec": spec,
        },
    )


def parse_openapi_dict(spec: dict[str, Any]) -> APISpec:
    """Parse OpenAPI specification from dict (already loaded).

    Args:
        spec: OpenAPI spec as dict

    Returns:
        APISpec object
    """
    # Similar to parse_openapi_spec but takes dict directly
    # This is useful for testing or when spec is loaded elsewhere

    # Get info
    info = spec.get("info", {})
    title = info.get("title", "API")
    version = info.get("version", "1.0.0")
    description = info.get("description", "")

    # Generate CLI name
    from cli4agent.utils.naming import make_valid_identifier, to_snake_case

    cli_name = make_valid_identifier(to_snake_case(title)) + "-cli"

    # Get base URL
    servers = spec.get("servers", [])
    base_url = servers[0].get("url", "/") if servers else "/"

    # Get components
    components = spec.get("components", {})
    if "definitions" in spec:
        components["schemas"] = spec.get("definitions", {})

    # Parse paths
    paths = spec.get("paths", {})
    commands = []

    for path, path_item in paths.items():
        for method, operation in path_item.items():
            if method.lower() in ["get", "post", "put", "delete", "patch", "options", "head"]:
                try:
                    cmd = parse_openapi_operation(path, method, operation, components)
                    commands.append(cmd)
                except ParseError as e:
                    # Re-raise ParseError (parameter conflicts, etc.) - these are user errors that need fixing
                    raise
                except Exception as e:
                    import warnings

                    warnings.warn(f"Failed to parse {method.upper()} {path}: {e}")

    # Detect auth type
    security_schemes = components.get("securitySchemes", {})
    auth_type = "none"

    for scheme_name, scheme_def in security_schemes.items():
        scheme_type = scheme_def.get("type", "")
        if scheme_type == "http":
            if scheme_def.get("scheme") == "bearer":
                auth_type = "bearer"
            elif scheme_def.get("scheme") == "basic":
                auth_type = "basic"
        elif scheme_type == "apiKey":
            # Check if this is a cookie-based auth
            if "cookie" in scheme_name.lower() or \
               scheme_def.get("name", "").lower() == "cookie" or \
               scheme_def.get("in", "").lower() == "cookie":
                auth_type = "cookie"
            else:
                auth_type = "apikey"
        elif scheme_type == "oauth2":
            auth_type = "bearer"  # Treat OAuth2 as bearer

        # Use first auth scheme found
        break

    return APISpec(
        name=cli_name,
        description=description,
        version=version,
        base_url=base_url,
        source_type="openapi",
        commands=commands,
        auth_type=auth_type,
    )
