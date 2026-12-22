"""Turns MCP tool definitions into the function-calling format LLM providers expect."""


def simplify_schema(node):
    """Flatten JSON Schema quirks that some providers reject: anyOf [X, null], default, title."""
    if isinstance(node, list):
        return [simplify_schema(x) for x in node]
    if not isinstance(node, dict):
        return node

    any_of = node.get("anyOf")
    if any_of:
        non_null = [x for x in any_of if x.get("type") != "null"]
        if len(non_null) == 1:
            rest = {k: v for k, v in node.items() if k != "anyOf"}
            return simplify_schema({**non_null[0], **rest})

    out = {}
    for key, value in node.items():
        if key in ("default", "title"):
            continue
        if key == "properties":                       # keys here are argument names, keep them all
            out[key] = {name: simplify_schema(sub) for name, sub in value.items()}
        else:
            out[key] = simplify_schema(value)
    return out


def allow_null_for_optional(schema):
    """Optional arguments may come back as null from some models. Say that is fine."""
    required = set(schema.get("required", []))
    for name, prop in schema.get("properties", {}).items():
        if name in required or not isinstance(prop, dict):
            continue
        t = prop.get("type")
        if isinstance(t, str):
            prop["type"] = [t, "null"]
        if "enum" in prop and None not in prop["enum"]:
            prop["enum"] = prop["enum"] + [None]
    return schema


def to_llm_tools(mcp_tools):
    return [
        {
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description or "",
                "parameters": allow_null_for_optional(simplify_schema(t.input_schema)),
            },
        }
        for t in mcp_tools
    ]