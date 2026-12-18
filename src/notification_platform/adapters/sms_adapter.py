from notification_platform.contracts.sender import NotificationSender
from notification_platform.domain.models import Notification, DeliveryResult
from notification_platform.providers.fake_providers import FakeSMSProvider

class SMSAdapter(NotificationSender):
    def __init__(self, provider: FakeSMSProvider):
        self.provider = provider

    @property
    def channel(self) -> str:
        return "sms"

    def send(self, notification: Notification) -> DeliveryResult:
        recipient = notification.recipient
        self.provider.send_sms(
            phone_number=recipient.phone,
            text=notification.message
        )

        return DeliveryResult(
            success=True,
            channel=self.channel,
            attempts=1
        )