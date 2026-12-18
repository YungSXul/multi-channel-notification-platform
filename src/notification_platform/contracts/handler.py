from abc import ABC, abstractmethod
from notification_platform.domain.models import Notification, DeliveryResult

class DeliveryHandler(ABC):
    def __init__(self):
        self._next_handler = None

    def set_next(self, handler):
        self._next_handler = handler
        return handler

    @abstractmethod
    def handle(self, notification: Notification) -> DeliveryResult:
        pass