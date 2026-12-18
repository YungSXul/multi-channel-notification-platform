from notification_platform.contracts.factory import SenderCreator
from notification_platform.contracts.sender import NotificationSender
from notification_platform.adapters.email_adapter import EmailAdapter
from notification_platform.adapters.sms_adapter import SMSAdapter
from notification_platform.adapters.push_adapter import PushAdapter
from notification_platform.adapters.messenger_adapter import MessengerAdapter
from notification_platform.providers.fake_providers import FakeEmailProvider, FakeSMSProvider, FakePushProvider, FakeMessengerProvider


class EmailSenderCreator(SenderCreator):
    def __init__(self, provider=None):
        self.provider = (
            provider if provider is not None
            else FakeEmailProvider()
        )

    def create_sender(self) -> NotificationSender:
        return EmailAdapter(self.provider)

class SMSSenderCreator(SenderCreator):
    def __init__(self, provider=None):
        self.provider = (
            provider if provider is not None
            else FakeSMSProvider()
        )

    def create_sender(self) -> NotificationSender:
        return SMSAdapter(self.provider)

class PushSenderCreator(SenderCreator):
    def __init__(self, provider=None):
        self.provider = (
            provider if provider is not None
            else FakePushProvider()
        )

    def create_sender(self) -> NotificationSender:
        return PushAdapter(self.provider)

class MessengerSenderCreator(SenderCreator):
    def __init__(self, provider=None):
        self.provider = (
            provider if provider is not None
            else FakeMessengerProvider()
        )

    def create_sender(self) -> NotificationSender:
        return MessengerAdapter(self.provider)