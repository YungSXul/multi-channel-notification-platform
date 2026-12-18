import pytest
from notification_platform.domain.models import Recipient, Notification
from notification_platform.domain.exceptions import TemporaryDeliveryError, PermanentDeliveryError
from notification_platform.providers.fake_providers import FakeEmailProvider, FakeSMSProvider, FakePushProvider, FakeMessengerProvider
from notification_platform.adapters.email_adapter import EmailAdapter
from notification_platform.adapters.sms_adapter import SMSAdapter
from notification_platform.adapters.push_adapter import PushAdapter
from notification_platform.adapters.messenger_adapter import MessengerAdapter

def create_test_notification(email="alex@example.com", phone="+15555550100", push_token="device_123", messenger_id="alex_messenger"):
    recipient = Recipient(
        name="Alex",
        email=email,
        phone=phone,
        push_token=push_token,
        messenger_id=messenger_id
    )

    return Notification(
        notification_id="TEST-001",
        recipient=recipient,
        message="Test message",
        subject="Test notification",
        priority="normal"
    )

def test_email_adapter():
    provider = FakeEmailProvider()
    adapter = EmailAdapter(provider)

    result = adapter.send(create_test_notification())

    assert result.success is True
    assert result.channel == "email"
    assert len(provider.sent_messages) == 1

def test_sms_adapter():
    provider = FakeSMSProvider()
    adapter = SMSAdapter(provider)

    result = adapter.send(create_test_notification())

    assert result.success is True
    assert result.channel == "sms"
    assert len(provider.sent_messages) == 1

def test_push_adapter():
    provider = FakePushProvider()
    adapter = PushAdapter(provider)

    result = adapter.send(create_test_notification())

    assert result.success is True
    assert result.channel == "push"
    assert len(provider.sent_messages) == 1

def test_messenger_adapter():
    provider = FakeMessengerProvider()
    adapter = MessengerAdapter(provider)

    result = adapter.send(create_test_notification())

    assert result.success is True
    assert result.channel == "messenger"
    assert len(provider.sent_messages) == 1

def test_temporary_provider_error():
    provider = FakePushProvider(failures_before_success=1)
    adapter = PushAdapter(provider)
    with pytest.raises(TemporaryDeliveryError):
        adapter.send(create_test_notification())

def test_missing_email():
    provider = FakeEmailProvider()
    adapter = EmailAdapter(provider)

    notification = create_test_notification(email="")

    with pytest.raises(PermanentDeliveryError):
        adapter.send(notification)