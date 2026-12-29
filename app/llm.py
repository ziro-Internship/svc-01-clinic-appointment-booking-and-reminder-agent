
"""Picks the language model for the clinic agent.

The real model is used when LLM_MODEL is configured.
OfflineLLM is a deterministic tool-calling simulator for local evaluations.
"""

import os
import re
import uuid
from datetime import datetime

from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    ToolMessage,
)

class OfflineLLM:
    """Deterministic stand-in for testing tool routing without API calls."""

    def bind_tools(self, tools):
        self.available_tools = {tool.name for tool in tools}
        return self

    def _call(self, name: str, args: dict) -> AIMessage:
        if name not in self.available_tools:
            return AIMessage(
                content=f"The required tool {name} is not available."
            )

        return AIMessage(
            content="",
            tool_calls=[
                {
                    "name": name,
                    "args": args,
                    "id": f"call_{uuid.uuid4().hex[:8]}",
                }
            ],
        )

    def _reply(self, text: str) -> AIMessage:
        return AIMessage(content=text)

    @staticmethod
    def _user_text(messages: list[BaseMessage]) -> str:
        return " ".join(
            str(message.content)
            for message in messages
            if isinstance(message, HumanMessage)
        )

    @staticmethod
    def _date_time(text: str):
        date_value = None
        time_value = None

        date_match = re.search(
            r"\b(?:January|February|March|April|May|June|July|"
            r"August|September|October|November|December)"
            r"\s+\d{1,2},\s+\d{4}\b",
            text,
            re.I,
        )

        if date_match:
            parsed = datetime.strptime(
                date_match.group(),
                "%B %d, %Y",
            )
            date_value = parsed.strftime("%Y-%m-%d")

        else:
            iso_match = re.search(
                r"\b\d{4}-\d{2}-\d{2}\b",
                text,
            )
            if iso_match:
                date_value = iso_match.group()

        time_match = re.search(
            r"\b(\d{1,2})(?::(\d{2}))?\s*(AM|PM)\b",
            text,
            re.I,
        )

        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2) or 0)
            period = time_match.group(3).upper()

            if period == "PM" and hour != 12:
                hour += 12
            elif period == "AM" and hour == 12:
                hour = 0

            time_value = f"{hour:02d}:{minute:02d}"

        else:
            time_match = re.search(
                r"\b([01]?\d|2[0-3]):([0-5]\d)\b",
                text,
            )
            if time_match:
                time_value = (
                    f"{int(time_match.group(1)):02d}:"
                    f"{time_match.group(2)}"
                )

        return date_value, time_value

    @staticmethod
    def _id(text: str, label: str):
        match = re.search(
            rf"\b{label}\s+ID\s*(\d+)\b",
            text,
            re.I,
        )
        return match.group(1) if match else None

    @staticmethod
    def _appointment_id(text: str):
        match = re.search(
            r"\b(?:appointment|calendar event)(?:\s+ID)?\s*(\d+)\b",
            text,
            re.I,
        )
        return match.group(1) if match else None

    def invoke(self, messages: list[BaseMessage]) -> AIMessage:
        last = messages[-1]

        # After a tool runs, provide a simple response.
        if isinstance(last, ToolMessage):
            return self._reply(
                f"Here is what I found: {last.content}"
            )

        text = self._user_text(messages)
        lower = text.lower()

        # Retrieve an existing appointment document.
        if "retrieve" in lower and "document" in lower:
            appointment_id = self._appointment_id(text)
            if appointment_id:
                return self._call(
                    "get_appointment_document",
                    {"appointment_id": appointment_id},
                )
            return self._reply("Please provide the appointment ID.")

        # Generate an appointment document.
        if "generate" in lower and "document" in lower:
            appointment_id = self._appointment_id(text)
            date_value, time_value = self._date_time(text)

            patient = re.search(
                r"for\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)",
                text,
            )
            doctor = re.search(
                r"\bwith\s+(Dr\.?\s+[A-Z][a-z]+"
                r"(?:\s+[A-Z][a-z]+)*)",
                text,
                re.I,
            )

            if not all([
                appointment_id,
                date_value,
                time_value,
                patient,
                doctor,
            ]):
                return self._reply(
                    "Please provide the appointment ID, patient name, "
                    "doctor name, date and time."
                )

            return self._call(
                "generate_appointment_document",
                {
                    "appointment_id": appointment_id,
                    "patient_name": patient.group(1),
                    "doctor_name": doctor.group(1),
                    "appointment_date": date_value,
                    "appointment_time": time_value,
                },
            )

        # Booking an appointment.
        if "book" in lower and "appointment" in lower:
            patient_id = self._id(text, "patient")
            doctor_id = self._id(text, "doctor")
            service_id = self._id(text, "service")
            date_value, time_value = self._date_time(text)

            if not all([
                patient_id,
                doctor_id,
                service_id,
                date_value,
                time_value,
            ]):
                return self._reply(
                    "To book an appointment, I need the patient ID, "
                    "doctor ID, service ID, appointment date and time."
                )

            return self._call(
                "book_appointment",
                {
                    "patient_id": patient_id,
                    "doctor_id": doctor_id,
                    "service_id": service_id,
                    "appointment_date": date_value,
                    "appointment_time": time_value,
                },
            )

        # Reschedule an appointment.
        if "reschedule" in lower or (
            "update" in lower and "calendar" in lower
        ):
            appointment_id = self._appointment_id(text)
            date_value, time_value = self._date_time(text)

            if not all([appointment_id, date_value, time_value]):
                return self._reply(
                    "Please provide the appointment ID, new date and time."
                )

            return self._call(
                "update_calendar_event",
                {
                    "appointment_id": appointment_id,
                    "date": date_value,
                    "time": time_value,
                },
            )

        # Cancel an appointment.
        if re.search(r"\bcancel(?:\s+the)?\s+appointment\b", lower):
            appointment_id = self._appointment_id(text)
            if appointment_id:
                return self._call(
                    "cancel_calendar_event",
                    {"appointment_id": appointment_id},
                )
            return self._reply("Please provide the appointment ID.")

        # Appointment reminder or confirmation.
        if "reminder" in lower or "confirmation" in lower:
            phone = re.search(
                r"\b(?:\+?\d[\d\s-]{8,}\d)\b",
                text,
            )

            if not phone:
                return self._reply(
                    "Please provide the patient's phone number "
                    "before preparing the appointment message."
                )

            date_value, time_value = self._date_time(text)
            patient = re.search(
                r"\bfor\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)",
                text,
            )

            if not all([date_value, time_value, patient]):
                return self._reply(
                    "Please provide the patient name, appointment date "
                    "and appointment time."
                )

            message_type = (
                "reminder" if "reminder" in lower else "confirmation"
            )

            return self._call(
                "send_appointment_message",
                {
                    "patient_name": patient.group(1),
                    "phone": phone.group().strip(),
                    "appointment_date": date_value,
                    "appointment_time": time_value,
                    "message_type": message_type,
                },
            )

        # Record a mock payment.
        if "record" in lower and "payment" in lower:
            appointment_id = self._appointment_id(text)
            amount_match = re.search(
                r"\b(?:payment of|amount of)\s*(\d+(?:\.\d+)?)",
                text,
                re.I,
            )
            method_match = re.search(
                r"\b(UPI|cash|card)\b",
                text,
                re.I,
            )

            if not all([appointment_id, amount_match, method_match]):
                return self._reply(
                    "Please provide the appointment ID, payment amount "
                    "and payment method."
                )

            return self._call(
                "record_mock_payment",
                {
                    "appointment_id": appointment_id,
                    "amount": float(amount_match.group(1)),
                    "payment_method": method_match.group(1).upper(),
                },
            )

        # Check payment status.
        if "payment" in lower and (
            "status" in lower or "check" in lower
        ):
            appointment_id = self._appointment_id(text)
            if appointment_id:
                return self._call(
                    "check_payment_status",
                    {"appointment_id": appointment_id},
                )
            return self._reply("Please provide the appointment ID.")

        # Search doctors.
        if (
            "doctor" in lower
            or "doctors" in lower
            or re.search(r"\bdr\.?\s", lower)
        ):
            if any(word in lower for word in ("all", "list", "show", "every")):
                query = "Dr."
            elif "cardiology" in lower:
                query = "cardiology"
            else:
                query = text

            return self._call(
                "search_doctors",
                {"query": query},
            )

         # Check calendar availability.
        if "availability" in lower or "available" in lower:
            date_value, time_value = self._date_time(text)
            if date_value and time_value:
                return self._call(
                "check_calendar_availability",
                {
                    "date": date_value,
                    "time": time_value,
                            },
                        )
                return self._reply(
                "Please provide the date and time to check availability."
                )
        

        # Search services.
        if "service" in lower or "services" in lower:
            query = (
                "general consultation"
                if "general consultation" in lower
                else text
            )
            return self._call(
                "search_services",
                {"query": query},
            )

        # Search clinic policies.
        if "policy" in lower or "policies" in lower:
            return self._call(
                "search_clinic_policies",
                {"query": text},
            )

        # Send a general message.
        send_match = re.search(
            r"\bsend\s+([A-Z][a-z]+)\s*(?::\s*|\s+(?:a\s+)?message\s+"
            r"(?:that\s+)?)(.+)",
            text,
            re.I,
        )

        if send_match:
            return self._call(
                "send_message",
                {
                    "to": send_match.group(1),
                    "text": send_match.group(2).strip(),
                },
            )

        # Look up records.
        lookup = re.search(
            r"(?:find|look ?up|search)\s+(.+)",
            text,
            re.I,
        )
        if lookup:
            return self._call(
                "lookup_record",
                {
                    "query": lookup.group(1).strip(" .?!"),
                },
            )

        if any(word in lower for word in ["hello", "hi", "hey"]):
            return self._reply(
                "Hello! I can help the clinic receptionist with "
                "appointments, doctors, services and clinic records."
            )

        return self._reply(
            "I can help the clinic receptionist manage appointments, "
            "doctor searches, services and clinic records."
        )


def get_llm():
    model = os.getenv("LLM_MODEL", "").strip()

    if not model:
        return OfflineLLM()

    from langchain.chat_models import init_chat_model

    return init_chat_model(model, temperature=0)
