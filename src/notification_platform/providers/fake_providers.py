from notification_platform.domain.exceptions import TemporaryDeliveryError, PermanentDeliveryError

class FakeProviderBase:
    def __init__(self, failures_before_success=0):
        if failures_before_success < 0:
            raise ValueError("Failure count cannot be negative")

        self.failures_before_success = failures_before_success
        self.sent_messages = []

    def _validate(self, value, field_name):
        if not value or not str(value).strip():
            raise PermanentDeliveryError(
                f"{field_name} is missing"
            )

    def _simulate_failure(self):
        if self.failures_before_success > 0:
            self.failures_before_success -= 1
            raise TemporaryDeliveryError(
                "Temporary provider failure"
            )

class FakeEmailProvider(FakeProviderBase):
    def send_email(self, address, subject, body):

        self._validate(address, "Email address")
        self._simulate_failure()
        self.sent_messages.append({
            "address": address,
            "subject": subject,
            "body": body
        })

        return True

class FakeSMSProvider(FakeProviderBase):
    def send_sms(self, phone_number, text):

        self._validate(phone_number, "Phone number")
        self._simulate_failure()
        self.sent_messages.append({
            "phone_number": phone_number,
            "text": text
        })

        return True

class FakePushProvider(FakeProviderBase):
    def publish_notification(self, device_token, payload):

        self._validate(device_token, "Push token")
        self._simulate_failure()
        self.sent_messages.append({
            "device_token": device_token,
            "payload": payload
        })

        return True

class FakeMessengerProvider(FakeProviderBase):
    def send_message(self, messenger_id, content):

        self._validate(messenger_id, "Messenger ID")
        self._simulate_failure()
        self.sent_messages.append({
            "messenger_id": messenger_id,
            "content": content
        })

        return True