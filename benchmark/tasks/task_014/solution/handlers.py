def make_handlers(names):
    handlers = []
    for name in names:
        handlers.append(lambda event, name=name: f"{name}:{event}")
    return handlers
