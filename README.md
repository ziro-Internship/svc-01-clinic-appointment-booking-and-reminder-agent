# SVC-01 · Clinic Appointment Booking & Reminder Agent

An AI-powered appointment management agent that helps small clinics handle patient bookings, rescheduling, cancellations, and appointment reminders through WhatsApp.

Built as part of the **Ziro.digital 20-Day Agent Internship**.

## Who uses it

- **Patients:** People who want to book, reschedule, or cancel clinic appointments without making phone calls.
- **Receptionists:** Clinic staff who currently manage appointments manually and spend time handling repetitive calls and reminders.
- **Clinic Administrators:** People responsible for managing appointment schedules and approving important administrative actions.

The agent aims to reduce receptionist workload, simplify appointment management, and help clinics reduce missed appointments.

Full details in `PROBLEM.md`.

## What it does

The planned features include:

- **Appointment Booking:** Helps patients check availability and book appointments.
- **Appointment Rescheduling:** Allows patients to request changes to existing appointments.
- **Appointment Cancellation:** Handles appointment cancellation requests.
- **WhatsApp Reminders:** Sends reminders to patients about upcoming appointments.
- **Human Approval:** Requests receptionist approval for bulk reminders and rescheduling broadcasts.
- **Appointment Management:** Helps clinic staff manage appointment information.

The agent will focus on administrative tasks and will not provide medical advice.

## How it works

The agent will use a LangGraph-based workflow to understand patient requests, identify the required action, and coordinate appointment-related operations.

Planned workflow:

```text
START
  |
Patient Request
  |
Understand Intent
  |
Check Appointment Details
  |
Determine Required Action
  |
Booking / Rescheduling / Cancellation
  |
Human Approval (when required)
  |
Execute Action
  |
Send Confirmation or Reminder
  |
END
```

## Technology Stack

- Python
- LangGraph
- LangChain
- FastAPI
- Pydantic
- Pytest
- Python-dotenv
- YAML configuration

## Run it

### 1. Clone the repository

```bash
git clone https://github.com/ziro-Internship/svc-01-clinic-appointment-booking-and-reminder-agent.git
cd svc-01-clinic-appointment-booking-and-reminder-agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Keep API keys and secrets in `.env`.

Clinic-specific and client settings belong in:

```text
config/client.yaml
```

Never commit actual API keys or passwords.

**Note:** Application execution instructions will be added as the development workflow is implemented.

## Tests and Evals

The project will use Pytest for testing and evaluation of the agent's workflows.

```bash
pytest -q
```

Evaluation scripts and reports will be added during development.

## Deploy

Deployment configuration will be added during the deployment phase.

## Repo Map

| Path | Purpose |
|---|---|
| `README.md` | Project overview and setup instructions |
| `PROBLEM.md` | Users, problems and user stories |
| `DATA_SCHEMA.md` | Data structure and fields |
| `DATA_CARD.md` | Dataset documentation |
| `DESIGN.md` | Agent architecture and workflow |
| `app/` | Application and agent implementation |
| `app/tools/` | Appointment-related tools |
| `app/prompts/` | Agent prompts |
| `tests/` | Test cases |
| `evals/` | Agent evaluation |
| `config/client.yaml` | Clinic and client settings |
| `.env.example` | Example environment variables |

## Security and Safety Rules

- Never commit `.env`, API keys, passwords, or secrets.
- Never expose real patient information.
- Keep clinic-specific settings in `config/client.yaml`.
- Obtain human approval before sending bulk reminders or rescheduling broadcasts.
- Do not provide medical advice.
- Protect patient information and appointment details.

## Development Progress

**Day 1 – Environment Setup**

- GitHub repository cloned.
- README.md reviewed.
- Python virtual environment created and activated.
- Project dependencies installed successfully.

Further development will follow the 20-day internship roadmap.