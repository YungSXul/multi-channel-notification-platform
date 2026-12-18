from notification_platform.contracts.sender import NotificationSender
from notification_platform.domain.models import Notification, DeliveryResult
from notification_platform.providers.fake_providers import FakePushProvider

class PushAdapter(NotificationSender):
    def __init__(self, provider: FakePushProvider):
        self.provider = provider

    @property
    def channel(self) -> str:
        return "push"

    def send(self, notification: Notification) -> DeliveryResult:
        recipient = notification.recipient
        payload = {
            "title": notification.subject,
            "body": notification.message,
            "priority": notification.priority
        }

        self.provider.publish_notification(
            device_token=recipient.push_token,
            payload=payload
        )

        return DeliveryResult(
            success=True,
            channel=self.channel,
            attempts=1
        )