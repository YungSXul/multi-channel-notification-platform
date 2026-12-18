import pytest
from notification_platform.contracts.sender import NotificationSender
from notification_platform.factories.sender_creators import EmailSenderCreator, SMSSenderCreator, PushSenderCreator, MessengerSenderCreator

@pytest.mark.parametrize(
    "creator_class, expected_channel",
    [
        (EmailSenderCreator, "email"),
        (SMSSenderCreator, "sms"),
        (PushSenderCreator, "push"),
        (MessengerSenderCreator, "messenger")
    ]
)
def test_factory_creates_correct_sender(creator_class, expected_channel):
    creator = creator_class()
    sender = creator.create_sender()

    assert isinstance(sender, NotificationSender)
    assert sender.channel == expected_channel

def test_factory_uses_custom_provider():
    from notification_platform.providers.fake_providers import FakeEmailProvider
    provider = FakeEmailProvider(failures_before_success=2)
    creator = EmailSenderCreator(provider)
    sender = creator.create_sender()

    assert sender.provider is provider