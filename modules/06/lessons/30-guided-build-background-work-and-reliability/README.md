# 30. Guided build: Background work and reliability

[Course index](../../../../README.md)

## Learning objective

Add the notification workflow and duplicate-request safeguard to the ticket service.

## Materials

Start with the [offline Stage 5 companion](../../../../labs/ticket-api/reliability/README.md) for this lesson’s runnable fixture and worked check. The downloads below are original references; any service-based commands there are not needed for the offline path.

For the integrated successor, see the [runnable lab and stage checks](../../../../labs/ticket-api/LABS.md). The original handouts below remain lesson-specific.

- [Ticket notification integration reference](resources/01-Ticket-notification-integration-reference.txt) — Copyable reference for connecting the existing authenticated ticket-create route to a PostgreSQL outbox and an in-app notification worker.

## Check your understanding

Ticket creation now has a defined notification path and duplicate safeguard.

## Next lesson

Next, interrupt the process and repeat a delivery to test the design.
