from abc import ABC, abstractmethod
from notification_platform.domain.models import Notification

class DeliveryStrategy(ABC):
    @abstractmethod
    def get_channel_order(self, notification: Notification) -> list[str]:
        pass