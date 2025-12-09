import random

tool_registry = {}

# A decorator to register tools easily
def register_tool(name):
    def decorator(func):
        tool_registry[name] = func
        return func
    return decorator

@register_tool("extract_functions")
def extract_functions(state: dict):
    code = state.get("code", "")
    return {"functions_found": ["func_a", "func_b"], "loc": len(code)}

@register_tool("check_complexity")
def check_complexity(state: dict):
    loc = state.get("loc", 0)
    complexity = "high" if loc > 50 else "low"
    return {"complexity": complexity}

@register_tool("detect_issues")
def detect_issues(state: dict):
    # Randomly simulate finding bugs (0, 1, or 3 issues)
    issues = random.choice([0, 1, 3]) 
    return {"issue_count": issues}

@register_tool("evaluate_quality")
def evaluate_quality(state: dict):
    issues = state.get("issue_count", 0)
    if issues == 0:
        return {"status": "passed"}
    else:
        return {"status": "failed"}

@register_tool("suggest_improvements")
def suggest_improvements(state: dict):
    print("Refining code... Fixing issues.")
    # We fix the code so the next loop passes
    return {"issue_count": 0, "refined": True}