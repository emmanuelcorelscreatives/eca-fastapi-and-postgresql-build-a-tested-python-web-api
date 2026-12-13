# 28. Idempotency

[Course index](../../../../README.md)

## Learning objective

Prevent repeated ticket-creation requests and notification deliveries from duplicating their intended effects.

## Materials

Start with the [offline Stage 5 companion](../../../../labs/ticket-api/reliability/README.md) for this lesson’s runnable fixture and worked check. The downloads below are original references; any service-based commands there are not needed for the offline path.

- [idempotency-demo-commands](resources/01-idempotency-demo-commands.txt) — Historical service-based demonstration; its schema and worker imports do not match the integrated repository. Use the companion’s adapted exercise rather than running these commands against this lab.
- [idempotency-boundary-checklist](resources/02-idempotency-boundary-checklist.txt) — Review an idempotent request or worker design before accepting it.

## Check your understanding

Repeated attempts should not multiply tickets or notification effects.

## Next lesson

Next, bound slow external calls and retain useful failure context.
