import baseline.naive_notifier as notifier
import pytest

@pytest.fixture(autouse=True)
def disable_file_logging(monkeypatch):
    monkeypatch.setattr(
        notifier,
        "save_history_event",
        lambda event: None
    )

@pytest.fixture
def test_notification():
    recipient = notifier.create_recipient(
        "Alex",
        "alex@example.com",
        "+15555550100",
        "device_123",
        "alex_messenger"
    )

    notification = notifier.create_notification(
        "TEST-001",
        recipient,
        "Test notification",
        "Test Subject",
        "normal"
    )
    return notification

def test_email_success(test_notification):
    history = []
    result = notifier.send_with_retry(
        "email",
        test_notification,
        max_attempts=3,
        failure_plan={"email": 0},
        delivery_history=history
    )
    assert result is True
    assert len(history) == 1
    assert history[0]["status"] == "SUCCESS"

def test_push_success_after_retries(test_notification):
    history = []
    result = notifier.send_with_retry(
        "push",
        test_notification,
        max_attempts=3,
        failure_plan={"push": 2},
        delivery_history=history
    )

    assert result is True
    assert len(history) == 3
    assert history[0]["status"] == "FAILED"
    assert history[1]["status"] == "FAILED"
    assert history[2]["status"] == "SUCCESS"

def test_fallback_from_push_to_sms(test_notification):
    history = []
    result = notifier.send_notification_with_fallback(
        test_notification,
        ["push", "sms"],
        max_attempts=3,
        failure_plan={
            "push": 3,
            "sms": 0
        },
        delivery_history=history
    )

    assert result == "sms"
    assert len(history) == 4
    assert history[-1]["channel"] == "sms"
    assert history[-1]["status"] == "SUCCESS"

def test_all_channels_failure(test_notification):
    history = []
    result = notifier.send_notification_with_fallback(
        test_notification,
        ["push", "sms", "email", "messenger"],
        max_attempts=3,
        failure_plan={
            "push": 3,
            "sms": 3,
            "email": 3,
            "messenger": 3
        },
        delivery_history=history
    )

    assert result is None
    assert len(history) == 12
    for event in history:
        assert event["status"] == "FAILED"

def test_missing_phone_number():
    recipient = notifier.create_recipient(
        "Alex",
        "alex@example.com",
        "",
        "device_123",
        "alex_messenger"
    )

    notification = notifier.create_notification(
        "TEST-002",
        recipient,
        "Test message",
        "Test",
        "normal"
    )

    history = []
    result = notifier.send_with_retry(
        "sms",
        notification,
        delivery_history=history
    )

    assert result is False
    assert len(history) == 1
    assert history[0]["status"] == "SKIPPED"

def test_delivery_report(test_notification):
    history = [{"channel": "email", "attempt": 1, "status": "SUCCESS"}]

    report = notifier.create_delivery_report(
        test_notification,
        "email",
        history
    )

    assert report["final_status"] == "SUCCESS"
    assert report["successful_channel"] == "email"
    assert report["total_attempts"] == 1