
# Client Adoption Guide

## 1. Overview

The SVC-01 Clinic Appointment Booking & Reminder Agent
is designed to support small clinics with appointment
booking, scheduling, reminders, and administrative tasks.

Client-specific settings are maintained separately from
the core application code.

## 2. Configuration

All client-specific settings are stored in:

`config/client.yaml`

Example:

```yaml
client_name: Sunrise Clinic
business_type: clinic
city: Hyderabad
language: en
timezone: Asia/Kolkata
contact_hours: "09:00-21:00"
currency: INR

needs_approval:
  - send_message
  - send_appointment_message
  - book_appointment
  - create_calendar_event
  - update_calendar_event
  - cancel_calendar_event
  - record_mock_payment
```

## 3. Onboarding a New Clinic

To onboard another clinic:

1. Copy the existing client configuration.
2. Update the clinic name.
3. Update the business type and city.
4. Set the preferred language and timezone.
5. Configure contact hours and currency.
6. Define actions requiring human approval.
7. Validate the configuration.
8. Run the client configuration tests.

## 4. Client Swap Test

A second sample client, Green Valley Clinic,
was used to verify configuration portability.

Test configuration:

- Client: Green Valley Clinic
- City: Bengaluru
- Timezone: Asia/Kolkata
- Currency: INR

The test confirms that the application can load
a different client's configuration without
overwriting the active Sunrise Clinic settings.

## 5. Human Approval

Sensitive actions require human approval before
execution.

These include appointment booking, sending
messages, calendar changes, and mock payment
recording.

Approval requirements are maintained in the
client configuration.

## 6. Validation

Run the client configuration tests:

```bash
pytest tests/test_client_config.py -v
```

Run the complete test suite:

```bash
pytest -q
```

## 7. Deployment

Configure the client's settings before deployment.

Keep API keys and credentials in environment
variables. Never commit secrets to GitHub.

## 8. Adoption Notes

The configuration loader and client swap test
demonstrate how the agent can support different
clinic configurations.

Additional client-specific integrations and
operational settings may require implementation
before production onboarding.
