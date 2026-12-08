def make_handlers(names):
    handlers = []
    for name in names:
        handlers.append(lambda event: f"{name}:{event}")
    return handlers
