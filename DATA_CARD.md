# Data Card – Clinic Appointment Booking & Reminder Agent

## 1. Dataset Overview

This dataset contains fictional synthetic data generated for the SVC-01 Clinic Appointment Booking & Reminder Agent.

It supports development and testing of appointment booking, rescheduling, cancellation, availability management, reminders, and receptionist approval workflows.

No real patient records or medical information are used.

## 2. Data Generation Method

- **Python Faker:** Generated fictional Indian-style names and other sample data using the `en_IN` locale.
- **Groq LLM:** Generated fictional approval request messages for bulk WhatsApp reminders and OPD appointment schedule changes.
- **Random generation:** Created appointment records, availability slots, reminder statuses, and relationships between records.
- **Random seed:** 42 (default).

## 3. Dataset Inventory

| File | Number of Records |
|---|---:|
| patients.csv | 60 |
| doctors.csv | 8 |
| services.csv | 5 |
| availability.csv | 720 |
| appointments.csv | 70 |
| reminders.csv | 42 |
| approval_requests.csv | 12 |
| **Total** | **917** |

> Note: The counts above represent the original generated dataset.
> Runtime testing may add appointment records or update availability
> statuses. The current working dataset may therefore differ.

## 4. Dataset Description

- **Patients:** Fictional patient IDs, Indian-style names, and dummy phone numbers.
- **Doctors:** Sample doctor names, specializations, and active status.
- **Services:** OPD consultation services, duration, and consultation fees in INR.
- **Availability:** Doctor appointment slots, dates, times, and availability status.
- **Appointments:** Sample bookings, patient and doctor references, appointment dates, and statuses.
- **Reminders:** Reminder schedules, WhatsApp channel, and delivery status examples.
- **Approval Requests:** Fictional receptionist approval messages for bulk reminders and appointment schedule changes.

## 5. Local Context

- Indian-style names generated using the Faker `en_IN` locale.
- Consultation fees represented in Indian Rupees (₹).
- Appointment workflows use OPD terminology.
- Dummy phone numbers are used for testing only.

## 6. Privacy and Safety

- All generated records are fictional.
- No real patient information or medical records are included.
- Dummy phone numbers must never be used to contact real people.
- Generated reminders are sample records only; no WhatsApp messages are sent.
- API credentials are stored locally in `.env` and must not be committed to GitHub.

## 7. Limitations

- The dataset is synthetic and does not represent a real clinic.
- Generated records are intended only for development and testing.
- Appointment dates, statuses, and availability are sample scenarios.
- The data is not suitable for real clinic operations or medical decision-making.

## 8. Reproducibility

Run the generator from the project root with:

```bash
python scripts/generate_data.py --seed 42
```
The generator creates seven CSV files in the `data/` directory:

- patients.csv
- doctors.csv
- services.csv
- availability.csv
- appointments.csv
- reminders.csv
- approval_requests.csv