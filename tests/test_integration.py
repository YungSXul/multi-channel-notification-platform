import pytest
from notification_platform.domain.models import Recipient, Notification
from notification_platform.domain.exceptions import PermanentDeliveryError
from notification_platform.providers.fake_providers import FakeEmailProvider, FakeSMSProvider, FakePushProvider, FakeMessengerProvider
from notification_platform.factories.sender_creators import EmailSenderCreator, SMSSenderCreator, PushSenderCreator, MessengerSenderCreator
from notification_platform.strategies.delivery_strategies import PushFirstStrategy, UrgentStrategy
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
        notification_id="INTEGRATION-001",
        recipient=recipient,
        message="Integration test message",
        subject="Integration Test",
        priority="normal"
    )

def create_test_service(failures=None):
    if failures is None:
        failures = {}

    email_provider = FakeEmailProvider(
        failures.get("email", 0)
    )

    sms_provider = FakeSMSProvider(
        failures.get("sms", 0)
    )

    push_provider = FakePushProvider(
        failures.get("push", 0)
    )

    messenger_provider = FakeMessengerProvider(
        failures.get("messenger", 0)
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

    providers = {
        "email": email_provider,
        "sms": sms_provider,
        "push": push_provider,
        "messenger": messenger_provider
    }

    return service, providers

def test_all_patterns_work_together():
    service, providers = create_test_service({
        "sms": 3,
        "push": 2
    })

    report = service.send(
        create_test_notification(),
        UrgentStrategy()
    )

    assert report.final_status == "SUCCESS"
    assert report.successful_channel == "push"
    assert report.total_attempts == 6
    assert len(providers["sms"].sent_messages) == 0
    assert len(providers["push"].sent_messages) == 1
    assert len(report.history) == 6

def test_permanent_error_switches_to_next_channel():
    service, providers = create_test_service()
    report = service.send(
        create_test_notification(phone=""),
        UrgentStrategy()
    )

    assert report.final_status == "SUCCESS"
    assert report.successful_channel == "push"
    assert report.history[0].status == "PERMANENT_FAILURE"
    assert len(providers["sms"].sent_messages) == 0
    assert len(providers["push"].sent_messages) == 1

def test_complete_delivery_failure():
    service, providers = create_test_service({
        "email": 3,
        "sms": 3,
        "push": 3,
        "messenger": 3
    })

    report = service.send(
        create_test_notification(),
        PushFirstStrategy()
    )

    assert report.final_status == "FAILED"
    assert report.total_attempts == 12
    assert report.successful_channel == ""
    for event in report.history:
        assert event.status == "FAILED"

    for provider in providers.values():
        assert len(provider.sent_messages) == 0