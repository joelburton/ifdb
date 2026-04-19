class IFDBError(Exception):
    pass


class IFDBNotFoundError(IFDBError):
    pass


class IFDBAuthError(IFDBError):
    pass
