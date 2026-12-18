from dataclasses import dataclass, field

@dataclass
class Recipient:
    name: str
    email: str = ""
    phone: str = ""
    push_token: str = ""
    messenger_id: str = ""

@dataclass
class Notification:
    notification_id: str
    recipient: Recipient
    message: str
    subject: str
    priority: str = "normal"

@dataclass
class DeliveryAttempt:
    timestamp: str
    channel: str
    attempt: int
    status: str
    details: str

@dataclass
class DeliveryResult:
    success: bool
    channel: str
    attempts: int
    error_message: str = ""

@dataclass
class DeliveryReport:
    notification_id: str
    recipient: str
    final_status: str
    successful_channel: str
    total_attempts: int
    history: list[DeliveryAttempt] = field(default_factory=list)