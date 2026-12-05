class ActiveUserDeletionError(Exception):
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

class UserRoleAlreadyExistsError(Exception):
    pass

class UserRoleDoesNotExistError(Exception):
    pass

class LastAdminRoleDeletionError(Exception):
    pass

class LastUserRoleDeletionError(Exception):
    pass

class LastAdminDeactivationError(Exception):
    pass