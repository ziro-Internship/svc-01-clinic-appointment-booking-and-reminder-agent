"""Central registry for clinic appointment agent tools."""

from app.tools.example_tool import lookup_record, send_message
from app.tools.search import search_doctors, search_services
from app.tools.messaging import send_appointment_message
from app.tools.payments import record_mock_payment, check_payment_status
from app.tools.knowledge_base import search_clinic_policies
from app.tools.booking import book_appointment
from app.tools.calendar import (
    check_calendar_availability,
    create_calendar_event,
    update_calendar_event,
    cancel_calendar_event,
)
from app.tools.documents import (
    generate_appointment_document,
    get_appointment_document,
)


TOOLS = [
    lookup_record,
    search_doctors,
    search_services,
    send_message,
    send_appointment_message,
    record_mock_payment,
    check_payment_status,
    check_calendar_availability,
    create_calendar_event,
    update_calendar_event,
    cancel_calendar_event,
    generate_appointment_document,
    get_appointment_document,
    search_clinic_policies,
    book_appointment,
]


NEEDS_APPROVAL = {
    "send_message",
    "send_appointment_message",
    "record_mock_payment",
    "create_calendar_event",
    "update_calendar_event",
    "cancel_calendar_event",
    "book_appointment",
}
