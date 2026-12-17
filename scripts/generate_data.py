
"""Generate fictional clinic data for the SVC-01 project.

Run:
    python scripts/generate_data.py
    python scripts/generate_data.py --seed 42

All records are fictional and for testing only.
"""

import argparse
import csv
import json
import os
import random
import urllib.request
from datetime import datetime, date, time, timedelta
from pathlib import Path
from dotenv import load_dotenv
load_dotenv()
from faker import Faker

fake = Faker("en_IN")

CITIES = [
    "Hyderabad", "Secunderabad", "Warangal",
    "Vijayawada", "Visakhapatnam"
]

SPECIALIZATIONS = [
    "General Physician", "Dermatology", "Cardiology",
    "Paediatrics", "Orthopaedics", "ENT",
    "Gynaecology", "Ophthalmology"
]

SERVICES = [
    ("General Consultation", 30, 500),
    ("Dermatology Consultation", 30, 700),
    ("Cardiology Consultation", 45, 1000),
    ("Paediatric Consultation", 30, 600),
    ("ENT Consultation", 30, 550),
]

def write_csv(folder, filename, rows):
    """Write rows to a CSV file."""
    if not rows:
        raise ValueError(f"No data generated for {filename}")

    with (folder / filename).open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Created {filename}: {len(rows)} rows")


def generate_llm_messages(count):
    """Generate approval messages using Groq when an API key is available."""
    api_key = os.getenv("GROQ_API_KEY")

    fallback = [
        "Please approve the appointment reminder notification for tomorrow.",
        "Please review and approve the proposed appointment schedule update.",
        "Kindly approve the bulk reminder for upcoming clinic appointments.",
        "Please review the proposed changes to appointment timings.",
    ]

    if not api_key:
        print("GROQ_API_KEY not found. Using fictional template messages.")
        return [fallback[i % len(fallback)] for i in range(count)]

    try:
        prompt = (
            f"Create exactly {count} short, professional, fictional approval "
            "request messages for a clinic receptionist. "
            "Only cover these two actions: bulk WhatsApp appointment reminders "
            "and appointment schedule changes. "
            "Use generic OPD appointment wording. "
            "Do not invent medical specialties, treatments, tests, or services. "
            "Do not mention email or SMS. "
            "Do not include patient names, phone numbers, medical details, "
            "or personal information. "
            "Each message should be one sentence. "
            "Return only a valid JSON array of strings."
        )


        payload = {
            "model": os.getenv("LLM_MODEL", "groq:llama-3.3-70b-versatile").split(":", 1)[-1],
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7
        }

        request = urllib.request.Request(
            "https://api.groq.com/openai/v1/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "SVC01-ClinicAppointmentAgent/1.0"
            },
            method="POST"
        )

        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))

        content = result["choices"][0]["message"]["content"]
        messages = json.loads(content)

        if isinstance(messages, list) and len(messages) >= count:
            print("Approval messages generated using Groq LLM.")
            return [str(message) for message in messages[:count]]

    except urllib.error.HTTPError as error:
        print("Groq HTTP error:", error.code)
        print("Groq response:", error.read().decode("utf-8"))
    
    except Exception as error:
        print(f"LLM unavailable; using template messages. Reason: {error}")
    
    return [fallback[i % len(fallback)] for i in range(count)]


def make_datetime(day, hour, minute=0):
    return datetime.combine(day, time(hour, minute))


def generate_data(seed=42):
    random.seed(seed)
    Faker.seed(seed)
    fake.seed_instance(seed)

    output = Path(__file__).resolve().parents[1] / "data"
    output.mkdir(parents=True, exist_ok=True)

    # 1. PATIENTS
    patients = []

    for i in range(1, 61):
        created = fake.date_time_between(
            start_date="-180d", end_date="now"
        )

        patients.append({
            "patient_id": i,
            "patient_name": fake.name(),
            # Reserved dummy numbers; never use for real WhatsApp messaging.
            "phone_number": f"+91000000{i:04d}",
            "created_at": created.strftime("%Y-%m-%d %H:%M:%S")
        })

    # 2. DOCTORS
    doctors = []

    for i, specialization in enumerate(SPECIALIZATIONS, start=101):
        doctors.append({
            "doctor_id": i,
            "doctor_name": f"Dr. {fake.name()}",
            "specialization": specialization,
            "is_active": True
        })

    # 3. SERVICES
    services = []

    for i, (name, duration, fee) in enumerate(SERVICES, start=201):
        services.append({
            "service_id": i,
            "service_name": name,
            "duration_minutes": duration,
            "consultation_fee_inr": fee,
            "is_active": True
        })

    # 4. AVAILABILITY
    availability = []
    slot_lookup = {}
    slot_id = 301

    today = date.today()

    for doctor in doctors:
        for day_offset in range(30):
            slot_date = today + timedelta(days=day_offset)

            # Create slots between 9 AM and 12 PM.
            for hour in range(9, 12):
                start = time(hour, 0)
                end = time(hour, 30)

                row = {
                    "slot_id": slot_id,
                    "doctor_id": doctor["doctor_id"],
                    "slot_date": slot_date.isoformat(),
                    "start_time": start.strftime("%H:%M"),
                    "end_time": end.strftime("%H:%M"),
                    "status": "AVAILABLE"
                }

                availability.append(row)
                slot_lookup[slot_id] = row
                slot_id += 1

    # 5. APPOINTMENTS
    appointments = []
    appointment_id = 401
    available_slots = availability.copy()
    random.shuffle(available_slots)

    for slot in available_slots[:70]:
        patient = random.choice(patients)
        doctor_id = slot["doctor_id"]

        service = random.choice(services)
        appointment_date = date.fromisoformat(slot["slot_date"])
        appointment_time = slot["start_time"]

        status = random.choices(
            ["BOOKED", "CANCELLED", "COMPLETED", "RESCHEDULED"],
            weights=[65, 15, 10, 10],
            k=1
        )[0]

        created_at = make_datetime(
            appointment_date - timedelta(days=random.randint(1, 10)),
            random.randint(9, 17)
        )

        appointments.append({
            "appointment_id": appointment_id,
            "patient_id": patient["patient_id"],
            "doctor_id": doctor_id,
            "service_id": service["service_id"],
            "slot_id": slot["slot_id"],
            "appointment_date": appointment_date.isoformat(),
            "appointment_time": appointment_time,
            "status": status,
            "created_at": created_at.strftime("%Y-%m-%d %H:%M:%S")
        })

        # Only BOOKED appointments occupy a slot.
        if status == "BOOKED":
            slot["status"] = "BOOKED"

        appointment_id += 1

    # 6. REMINDERS
    reminders = []
    reminder_id = 501

    for appointment in appointments:
        if appointment["status"] != "BOOKED":
            continue

        appointment_date = date.fromisoformat(
            appointment["appointment_date"]
        )

        scheduled = make_datetime(
            appointment_date - timedelta(days=1), 9
        )

        reminder_status = random.choice(["PENDING", "SENT", "FAILED"])

        sent_at = ""
        if reminder_status == "SENT":
            sent_at = scheduled.strftime("%Y-%m-%d %H:%M:%S")

        reminders.append({
            "reminder_id": reminder_id,
            "appointment_id": appointment["appointment_id"],
            "scheduled_at": scheduled.strftime("%Y-%m-%d %H:%M:%S"),
            "sent_at": sent_at,
            "channel": "WhatsApp",
            "status": reminder_status
        })

        reminder_id += 1

    # 7. APPROVAL REQUESTS
    approval_messages = generate_llm_messages(12)
    approval_requests = []

    for i in range(12):
        created = fake.date_time_between(
            start_date="-30d", end_date="now"
        )

        status = random.choice(["PENDING", "APPROVED", "REJECTED"])

        approved_by = ""
        approved_at = ""

        if status == "APPROVED":
            approved_by = "Clinic Admin"
            approved_at = (
                created + timedelta(hours=random.randint(1, 24))
            ).strftime("%Y-%m-%d %H:%M:%S")

        elif status == "REJECTED":
            approved_by = "Clinic Admin"
            approved_at = (
                created + timedelta(hours=random.randint(1, 24))
            ).strftime("%Y-%m-%d %H:%M:%S")

        approval_requests.append({
            "request_id": 601 + i,
            "request_type": random.choice(
                ["BULK_REMINDER", "BULK_RESCHEDULE"]
            ),
            "requested_by": "Receptionist",
            "message": approval_messages[i],
            "status": status,
            "approved_by": approved_by,
            "created_at": created.strftime("%Y-%m-%d %H:%M:%S"),
            "approved_at": approved_at
        })

    # Write all seven CSV files.
    datasets = [
        ("patients.csv", patients),
        ("doctors.csv", doctors),
        ("services.csv", services),
        ("availability.csv", availability),
        ("appointments.csv", appointments),
        ("reminders.csv", reminders),
        ("approval_requests.csv", approval_requests)
    ]

    print("\nGenerating clinic datasets...\n")

    for filename, rows in datasets:
        write_csv(output, filename, rows)

    print("\nAll seven datasets generated successfully.")
    print(f"Output folder: {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    generate_data(args.seed)
