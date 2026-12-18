from abc import ABC, abstractmethod
from notification_platform.domain.models import Notification, DeliveryResult

class NotificationSender(ABC):
    @property
    @abstractmethod
    def channel(self) -> str:
        pass

    @abstractmethod
    def send(self, notification: Notification) -> DeliveryResult:
        pass