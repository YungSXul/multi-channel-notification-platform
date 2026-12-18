class DeliveryError(Exception):
    """Base exception for notification delivery errors."""

class TemporaryDeliveryError(DeliveryError):
    """Error that may disappear after retrying."""

class PermanentDeliveryError(DeliveryError):
    """Error that cannot be fixed by retrying."""