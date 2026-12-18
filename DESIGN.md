
# Agent Design – Clinic Appointment Booking & Reminder Agent

## 1. Overview

The Clinic Appointment Booking & Reminder Agent helps clinic receptionists manage OPD appointments.

The agent supports:
- Checking doctor availability.
- Booking appointments.
- Rescheduling appointments.
- Cancelling appointments.
- Preparing WhatsApp reminders.
- Requesting human approval before bulk actions.

The primary user is the clinic receptionist or administrator.

The agent does not provide medical advice or diagnosis.

## 2. LangGraph Workflow Diagram

```mermaid
flowchart TD
    A([START]) --> B[Receive Receptionist Request]
    B --> C[Initialize Agent State]
    C --> D[Understand Intent]
    D --> E{Intent Router}

    E -->|Availability| F[Check Availability]
    E -->|Booking| G[Validate Booking]
    E -->|Reschedule| H[Validate Reschedule]
    E -->|Cancellation| I[Validate Cancellation]
    E -->|Bulk Reminder| J[Prepare Bulk Reminders]
    E -->|Bulk Schedule Change| K[Prepare Schedule Changes]
    E -->|Unknown| L[Ask Clarification]

    F --> M[Generate Response]
    G --> N[Book Appointment]
    H --> O[Reschedule Appointment]
    I --> P[Cancel Appointment]

    N --> M
    O --> M
    P --> M

    J --> Q[Human Approval]
    K --> Q

    Q --> R{Receptionist Decision}
    R -->|Approved Reminder| S[Send WhatsApp Reminders]
    R -->|Approved Changes| T[Update Appointments]
    R -->|Rejected| U[Record Rejection]

    S --> M
    T --> M
    U --> M
    L --> M

    M --> V([END])
```

## 3. Agent State

The shared LangGraph state stores information throughout the workflow.

| Key | What it holds |
|---|---|
| messages | Conversation history |
| user_id | Receptionist identifier |
| user_message | Incoming request |
| intent | Detected request type |
| patient_id | Patient identifier |
| doctor_id | Doctor identifier |
| appointment_id | Appointment identifier |
| appointment_date | Requested appointment date |
| appointment_time | Requested appointment time |
| available_slots | Available appointment slots |
| pending_action | Action waiting for approval |
| approval_required | Whether approval is required |
| approval_status | Pending, approved, or rejected |
| response | Final response |
| error | Error details |

## 4. Agent Tools

| Tool | What it does | Needs approval? |
|---|---|---|
| check_availability | Searches available doctor slots | No |
| book_appointment | Books an available appointment | No |
| reschedule_appointment | Changes an appointment slot | No |
| cancel_appointment | Cancels an appointment | No |
| get_appointment_details | Retrieves appointment details | No |
| prepare_bulk_reminders | Prepares bulk WhatsApp reminders | Approval before sending |
| prepare_bulk_reschedule | Prepares bulk schedule changes | Approval before execution |
| send_whatsapp_reminder | Sends approved WhatsApp reminders | Yes, for bulk sending |

All tools must validate the required data before execution.

## 5. Routing

The intent router selects the workflow based on the receptionist's request.

- Availability request → Check availability.
- Booking request → Validate and book appointment.
- Rescheduling request → Validate and reschedule.
- Cancellation request → Validate and cancel.
- Bulk reminder request → Prepare reminders and request approval.
- Bulk schedule change → Prepare changes and request approval.
- Unknown or incomplete request → Ask for clarification.

LangGraph conditional edges will be used to route requests.

## 6. Human Approval Points

### Approval Point 1: Bulk WhatsApp Reminders

1. Receptionist requests bulk reminders.
2. Agent prepares reminder messages.
3. Agent pauses and requests receptionist approval.
4. If approved, reminders are sent.
5. If rejected, no messages are sent.

### Approval Point 2: Bulk Schedule Changes

1. Receptionist requests bulk appointment changes.
2. Agent prepares proposed changes.
3. Agent pauses and requests receptionist approval.
4. If approved, schedule changes are executed.
5. If rejected, no changes are made.

LangGraph human-in-the-loop interrupts will be used to pause execution and wait for approval.

## 7. What the Agent Must Never Do

- Send bulk WhatsApp messages without receptionist approval.
- Execute bulk schedule changes without approval.
- Book an unavailable appointment slot.
- Create duplicate active bookings for the same slot.
- Share one patient's information with another.
- Invent appointment details or consultation fees.
- Expose API keys or credentials.
- Provide medical advice, diagnosis, or treatment recommendations.
- Send messages to real patients during synthetic-data testing.

## 8. Error Handling

- Ask for missing appointment details.
- Handle unavailable appointment slots.
- Validate patient, doctor, and appointment identifiers.
- Prevent duplicate bookings.
- Handle rejected approval requests.
- Record errors and approval decisions.
- Return clear responses to the receptionist.

## 9. Implementation Plan

1. Define the LangGraph state.
2. Create workflow nodes.
3. Implement appointment tools.
4. Configure conditional routing.
5. Add human approval using interrupts.
6. Connect the Groq LLM.
7. Test appointment workflows.
8. Integrate WhatsApp communication.

## 10. Expected Outcome

The planned agent will help receptionists manage clinic appointment workflows through a structured LangGraph architecture.

It will use shared state, tools, conditional routing, and human approval to manage appointment operations safely.

This document describes the proposed design. Implementation will be completed in subsequent development stages.
