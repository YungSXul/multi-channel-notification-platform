from notification_platform.contracts.sender import NotificationSender
from notification_platform.domain.models import Notification, DeliveryResult
from notification_platform.providers.fake_providers import FakeMessengerProvider

class MessengerAdapter(NotificationSender):
    def __init__(self, provider: FakeMessengerProvider):
        self.provider = provider

    @property
    def channel(self) -> str:
        return "messenger"

    def send(self, notification: Notification) -> DeliveryResult:
        recipient = notification.recipient
        content = (
            f"{notification.subject}: {notification.message}"
        )

        self.provider.send_message(
            messenger_id=recipient.messenger_id,
            content=content
        )

        return DeliveryResult(
            success=True,
            channel=self.channel,
            attempts=1
        )