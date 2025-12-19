from typing import Any, Dict

def toml_value(v: Any) -> str:
    if isinstance(v, int):
        return str(v)
    if isinstance(v, str):
        return f'"{v}"'
    if isinstance(v, list):
        return "[" + ", ".join(toml_value(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k} = {toml_value(vv)}" for k, vv in v.items()) + " }"
    raise TypeError("неподдерживаемый тип")

def emit_toml(obj: Any) -> str:
    if not isinstance(obj, dict):
        obj = {"value": obj}
    return "\n".join(f"{k} = {toml_value(v)}" for k, v in obj.items())
