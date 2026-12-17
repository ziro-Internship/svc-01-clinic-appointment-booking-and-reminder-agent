# Data Schema – Clinic Appointment Booking & Reminder Agent

## 1. Overview

This document defines the synthetic data schema for the Clinic Appointment Booking & Reminder Agent.

The agent uses structured clinic data to manage patient information, doctors, services, appointment availability, bookings, reminders, and receptionist approvals.

All sample records in this document are fictional and created only for development and testing.

## 2. Database Tables

### Table 1: Patients

Stores basic patient information.

| Field | Data Type | Description |
|---|---|---|
| patient_id | INTEGER (PK) | Unique patient ID |
| patient_name | VARCHAR(100) | Patient name |
| phone_number | VARCHAR(15) | WhatsApp contact number |
| created_at | DATETIME | Registration date and time |

Sample rows:

| patient_id | patient_name | phone_number | created_at |
|---|---|---|---|
| 1 | Aarav Sharma | +910000000001 | 2026-12-01 09:00:00 |
| 2 | Priya Reddy | +910000000002 | 2026-12-02 10:30:00 |

### Table 2: Doctors

Stores clinic doctor details.

| Field | Data Type | Description |
|---|---|---|
| doctor_id | INTEGER (PK) | Unique doctor ID |
| doctor_name | VARCHAR(100) | Doctor name |
| specialization | VARCHAR(100) | Medical specialization |
| is_active | BOOLEAN | Whether doctor is available for booking |

Sample rows:

| doctor_id | doctor_name | specialization | is_active |
|---|---|---|---|
| 101 | Dr. Ananya Rao | General Physician | TRUE |
| 102 | Dr. Rahul Mehta | Dermatology | TRUE |

### Table 3: Services

Stores appointment service information.

| Field | Data Type | Description |
|---|---|---|
| service_id | INTEGER (PK) | Unique service ID |
| service_name | VARCHAR(100) | Name of service |
| duration_minutes | INTEGER | Appointment duration |
| consultation_fee_inr | INTEGER | Consultation fee in Indian Rupees |
| is_active | BOOLEAN | Whether service is available |

Sample rows:

| service_id | service_name | duration_minutes | is_active |
|---|---|---|---|
| 201 | General Consultation | 30 | TRUE |
| 202 | Dermatology Consultation | 30 | TRUE |

### Table 4: Availability

Stores available appointment slots for doctors.

| Field | Data Type | Description |
|---|---|---|
| slot_id | INTEGER (PK) | Unique slot ID |
| doctor_id | INTEGER (FK) | Reference to Doctors |
| slot_date | DATE | Available appointment date |
| start_time | TIME | Slot starting time |
| end_time | TIME | Slot ending time |
| status | VARCHAR(20) | AVAILABLE or BOOKED |

Sample rows:

| slot_id | doctor_id | slot_date | start_time | end_time | status |
|---|---|---|---|---|---|
| 301 | 101 | 2026-12-17 | 09:00 | 09:30 | AVAILABLE |
| 302 | 101 | 2026-12-17 | 09:30 | 10:00 | AVAILABLE |
| 303 | 102 | 2026-12-17 | 10:00 | 10:30 | AVAILABLE |

### Table 5: Appointments

Stores patient appointment bookings and their status.

| Field | Data Type | Description |
|---|---|---|
| appointment_id | INTEGER (PK) | Unique appointment ID |
| patient_id | INTEGER (FK) | Reference to Patients |
| doctor_id | INTEGER (FK) | Reference to Doctors |
| service_id | INTEGER (FK) | Reference to Services |
| slot_id | INTEGER (FK) | Reference to Availability |
| appointment_date | DATE | Appointment date |
| appointment_time | TIME | Appointment time |
| status | VARCHAR(20) | BOOKED, CANCELLED, COMPLETED, or RESCHEDULED |
| created_at | DATETIME | Booking creation time |

Sample rows:

| appointment_id | patient_id | doctor_id | service_id | slot_id | appointment_date | appointment_time | status |
|---|---|---|---|---|---|---|---|
| 401 | 1 | 101 | 201 | 301 | 2026-12-17 | 09:00 | BOOKED |
| 402 | 2 | 102 | 202 | 303 | 2026-12-17 | 10:00 | BOOKED |

### Table 6: Reminders

Tracks appointment reminder messages.

| Field | Data Type | Description |
|---|---|---|
| reminder_id | INTEGER (PK) | Unique reminder ID |
| appointment_id | INTEGER (FK) | Reference to Appointments |
| scheduled_at | DATETIME | Reminder scheduled time |
| sent_at | DATETIME | Actual sending time |
| channel | VARCHAR(20) | WhatsApp |
| status | VARCHAR(20) | PENDING, SENT, or FAILED |

Sample rows:

| reminder_id | appointment_id | scheduled_at | sent_at | channel | status |
|---|---|---|---|---|---|
| 501 | 401 | 2026-12-16 09:00:00 | NULL | WhatsApp | PENDING |
| 502 | 402 | 2026-12-16 10:00:00 | NULL | WhatsApp | PENDING |

### Table 7: Approval Requests

Stores receptionist approval requests for bulk notifications.

| Field | Data Type | Description |
|---|---|---|
| request_id | INTEGER (PK) | Unique request ID |
| request_type | VARCHAR(30) | BULK_REMINDER or BULK_RESCHEDULE |
| requested_by | VARCHAR(100) | Staff member requesting approval |
| message | TEXT | Proposed notification message |
| status | VARCHAR(20) | PENDING, APPROVED, or REJECTED |
| approved_by | VARCHAR(100) | Receptionist or administrator approving |
| created_at | DATETIME | Request creation time |
| approved_at | DATETIME | Approval time |

Sample rows:

| request_id | request_type | requested_by | message | status | approved_by |
|---|---|---|---|---|---|
| 601 | BULK_REMINDER | Receptionist | Reminder for tomorrow's appointments | PENDING | NULL |
| 602 | BULK_RESCHEDULE | Receptionist | Notification about schedule changes | APPROVED | Clinic Admin |

## 3. Relationships Between Tables

- One patient can have multiple appointments.
- One doctor can have multiple appointment slots.
- One service can be associated with multiple appointments.
- One availability slot can be assigned to only one active appointment.
- One appointment can have multiple reminder records.
- Approval requests are used to control bulk notifications.

## 4. Primary Keys and Foreign Keys

- `patient_id` uniquely identifies each patient.
- `doctor_id` uniquely identifies each doctor.
- `service_id` uniquely identifies each service.
- `slot_id` uniquely identifies each availability slot.
- `appointment_id` uniquely identifies each appointment.
- `reminder_id` uniquely identifies each reminder.
- `request_id` uniquely identifies each approval request.

Foreign key relationships:

- Appointments.patient_id → Patients.patient_id
- Appointments.doctor_id → Doctors.doctor_id
- Appointments.service_id → Services.service_id
- Appointments.slot_id → Availability.slot_id
- Availability.doctor_id → Doctors.doctor_id
- Reminders.appointment_id → Appointments.appointment_id

## 5. Data Validation Rules

1. Patient phone numbers must be validated before appointment requests are processed.
2. A patient must reference an existing patient record.
3. An appointment must reference an active doctor and service.
4. Only available slots can be booked.
5. A slot cannot have more than one active booking.
6. Cancelled appointments must not remain as active bookings.
7. Rescheduling must check the availability of the new slot.
8. Reminders should only be sent for valid, active appointments.
9. Bulk notifications must not be sent without receptionist approval.
10. All date and time values should use a consistent clinic-configured timezone.

## 6. Synthetic Data Usage

The sample records are fictional and are intended for:

- Testing appointment booking workflows.
- Testing rescheduling and cancellation.
- Checking doctor availability.
- Testing appointment reminder scheduling.
- Testing receptionist approval workflows.
- Validating duplicate-booking prevention.

No real patient information or medical records are included.

## 7. Expected Outcome

This schema provides the structured data foundation for the Clinic Appointment Booking & Reminder Agent.

It will help the agent retrieve appointment information, check availability, manage bookings, schedule reminders, and enforce receptionist approval for bulk communications.