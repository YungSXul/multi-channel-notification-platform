from abc import ABC, abstractmethod
from notification_platform.contracts.sender import NotificationSender

class SenderCreator(ABC):
    @abstractmethod
    def create_sender(self) -> NotificationSender:
        pass