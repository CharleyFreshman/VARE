class BackendError(Exception):
    pass


class BackendUnavailable(BackendError):
    pass


class RateLimited(BackendError):
    pass


class ServerError(BackendError):
    pass


class BadOutput(BackendError):
    pass
