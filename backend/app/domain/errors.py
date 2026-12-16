class DomainError(Exception):
    pass


class InvalidPhone(DomainError):
    pass


class InvalidCredentials(DomainError):
    pass


class PhoneTaken(DomainError):
    pass
