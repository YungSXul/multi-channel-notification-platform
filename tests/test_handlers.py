import pytest
from notification_platform.domain.models import Recipient, Notification
from notification_platform.domain.exceptions import DeliveryError
from notification_platform.providers.fake_providers import FakeEmailProvider, FakeSMSProvider, FakePushProvider, FakeMessengerProvider
from notification_platform.factories.sender_creators import EmailSenderCreator, SMSSenderCreator, PushSenderCreator, MessengerSenderCreator
from notification_platform.strategies.delivery_strategies import PushFirstStrategy, EmailFirstStrategy, UrgentStrategy
from notification_platform.services.notification_service import NotificationService

def create_test_notification(phone="+15555550100"):
    recipient = Recipient(
        name="Alex",
        email="alex@example.com",
        phone=phone,
        push_token="device_123",
        messenger_id="alex_messenger"
    )

    return Notification(
        notification_id="TEST-CHAIN",
        recipient=recipient,
        message="Test notification",
        subject="System Alert",
        priority="normal"
    )

def create_service(failures=None):
    if failures is None:
        failures = {}

    email_provider = FakeEmailProvider(
        failures_before_success=failures.get("email", 0)
    )

    sms_provider = FakeSMSProvider(
        failures_before_success=failures.get("sms", 0)
    )

    push_provider = FakePushProvider(
        failures_before_success=failures.get("push", 0)
    )

    messenger_provider = FakeMessengerProvider(
        failures_before_success=failures.get("messenger", 0)
    )

    creators = {
        "email": EmailSenderCreator(email_provider),
        "sms": SMSSenderCreator(sms_provider),
        "push": PushSenderCreator(push_provider),
        "messenger": MessengerSenderCreator(messenger_provider)
    }

    service = NotificationService(
        sender_creators=creators,
        max_attempts=3
    )

    return service

def test_push_failure_fallback_to_sms():
    service = create_service({
        "push": 3
    })

    report = service.send(
        create_test_notification(),
        PushFirstStrategy()
    )

    assert report.final_status == "SUCCESS"
    assert report.successful_channel == "sms"
    assert report.total_attempts == 4
    assert [item.channel for item in report.history] == [
        "push", "push", "push", "sms"
    ]

def test_email_first_strategy():
    service = create_service()
    report = service.send(
        create_test_notification(),
        EmailFirstStrategy()
    )

    assert report.final_status == "SUCCESS"
    assert report.successful_channel == "email"
    assert report.total_attempts == 1

def test_permanent_error_skips_current_channel():
    service = create_service()
    report = service.send(
        create_test_notification(phone=""),
        UrgentStrategy()
    )
    assert report.final_status == "SUCCESS"
    assert report.successful_channel == "push"
    assert report.history[0].channel == "sms"
    assert report.history[0].status == "PERMANENT_FAILURE"
    assert report.history[1].channel == "push"
    assert report.history[1].status == "SUCCESS"

def test_all_channels_failure():
    service = create_service({
        "push": 3,
        "sms": 3,
        "email": 3,
        "messenger": 3
    })

    report = service.send(
        create_test_notification(),
        PushFirstStrategy()
    )

    assert report.final_status == "FAILED"
    assert report.successful_channel == ""
    assert report.total_attempts == 12
    for item in report.history:
        assert item.status == "FAILED"

def test_strategy_with_unknown_channel():
    class InvalidStrategy:
        def get_channel_order(self, notification):
            return ["unknown_channel"]
    service = create_service()
    with pytest.raises(ValueError):
        service.send(
            create_test_notification(),
            InvalidStrategy()
        )

def test_strategy_with_duplicate_channels():
    class DuplicateStrategy:
        def get_channel_order(self, notification):
            return ["email", "email", "sms"]
    service = create_service()
    with pytest.raises(ValueError):
        service.send(
            create_test_notification(),
            DuplicateStrategy()
        )

def test_empty_channel_order():
    class EmptyStrategy:
        def get_channel_order(self, notification):
            return []
    service = create_service()
    with pytest.raises(ValueError):
        service.send(
            create_test_notification(),
            EmptyStrategy()
        )