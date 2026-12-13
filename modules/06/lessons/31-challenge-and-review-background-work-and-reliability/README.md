# 31. Challenge and review: Background work and reliability

[Course index](../../../../README.md)

## Learning objective

Show how the notification design responds to a process crash and repeated delivery.

## Materials

Start with the [offline Stage 5 companion](../../../../labs/ticket-api/reliability/README.md) for this lesson’s runnable fixture and worked check. The downloads below are original references; any service-based commands there are not needed for the offline path.

- [Notification interruption and replay rehearsal](resources/01-Notification-interruption-and-replay-rehearsal.txt) — Run the controlled PostgreSQL scenario in order and retain each observed status-and-effect result.
- [Crash and repeated-delivery review](resources/02-Crash-and-repeated-delivery-review.txt) — Compare observed states with the intended effect and record the design boundary.

## Check your understanding

The design now states and demonstrates its crash and repeated-delivery behavior.

## Next lesson

Next, build isolated pytest fixtures for dependable regression checks.
