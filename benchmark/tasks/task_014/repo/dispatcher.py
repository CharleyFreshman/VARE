from handlers import make_handlers


def dispatch(names):
    return [handler("evt") for handler in make_handlers(names)]


def dispatch_pairs(names):
    return dict(zip(names, dispatch(names)))
