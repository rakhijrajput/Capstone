class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


class InvalidRepositoryBackendError(ValueError):
    pass