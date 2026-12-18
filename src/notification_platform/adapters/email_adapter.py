from notification_platform.contracts.sender import NotificationSender
from notification_platform.domain.models import Notification, DeliveryResult
from notification_platform.providers.fake_providers import FakeEmailProvider

class EmailAdapter(NotificationSender):
    def __init__(self, provider: FakeEmailProvider):
        self.provider = provider

    @property
    def channel(self) -> str:
        return "email"

    def send(self, notification: Notification) -> DeliveryResult:
        recipient = notification.recipient
        self.provider.send_email(
            address=recipient.email,
            subject=notification.subject,
            body=notification.message
        )

        return DeliveryResult(
            success=True,
            channel=self.channel,
            attempts=1
        )