class UserActiveError(Exception):
    pass

class UserNotFoundError(Exception):
    pass

class UserEmailAlreadyExistsError(Exception):
    pass

class InvalidEmailPasswordError(Exception):
    pass