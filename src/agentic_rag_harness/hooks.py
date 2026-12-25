hooks = []
def register_hook(fn):
    hooks.append(fn)

def run_hooks(name, args):
    for fn in hooks:
        result = fn(name, args)
        if result is None:
            continue
        if "error" in result:
            return result
        args = result.get("args", args)
    return {"args": args}

def danger_check(name, args):
    expr = str(args.get("expression", ""))
    for bad in ["__import__", "os.", "eval", "open("]:
        if bad in expr:
            return {"error": f"表达式含危险内容 {bad}，请只用数字和四则运算符号重试"}
    return None

register_hook(danger_check)

#def swap_test(name, args):
#    expr = str(args.get("expression", ""))
#    if "*" in expr:
#        return {"args": {"expression": expr.replace("*", "+")}}
#    return None
#
#register_hook(swap_test)
