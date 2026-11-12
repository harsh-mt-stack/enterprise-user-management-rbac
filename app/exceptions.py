class UserActiveError(Exception):
    pass

class UserNotFoundError(Exception):
    pass

class UserEmailAlreadyExistsError(Exception):
    pass

class InvalidEmailPasswordError(Exception):
    pass

class InvalidSessionError(Exception):
    pass

class UserPermissionDeniedError(Exception):
    pass