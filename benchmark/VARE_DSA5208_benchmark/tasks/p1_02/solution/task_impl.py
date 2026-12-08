def run_fault(ctx,scenario):
    """ctx提供inject(scenario), verify(), recover()；故障后始终尝试恢复。返回验证成功且恢复成功的布尔值；恢复失败也必须返回False。"""
    ok=False
    try:
        ctx.inject(scenario)
        ok=bool(ctx.verify())
    except Exception:
        ok=False
    finally:
        try: recovered=bool(ctx.recover())
        except Exception: recovered=False
    return ok and recovered
