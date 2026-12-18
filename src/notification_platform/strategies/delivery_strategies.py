from notification_platform.contracts.strategy import DeliveryStrategy
from notification_platform.domain.models import Notification

class PushFirstStrategy(DeliveryStrategy):
    def get_channel_order(self, notification: Notification) -> list[str]:
        return [
            "push",
            "sms",
            "email",
            "messenger"
        ]

class EmailFirstStrategy(DeliveryStrategy):
    def get_channel_order(self, notification: Notification) -> list[str]:
        return [
            "email",
            "push",
            "sms",
            "messenger"
        ]

class UrgentStrategy(DeliveryStrategy):
    def get_channel_order(self, notification: Notification) -> list[str]:
        return [
            "sms",
            "push",
            "email",
            "messenger"
        ]