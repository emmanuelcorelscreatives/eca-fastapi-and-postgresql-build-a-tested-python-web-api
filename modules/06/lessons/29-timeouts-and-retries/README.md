# 29. Timeouts and retries

[Course index](../../../../README.md)

## Learning objective

Set bounded external-call behavior and preserve the context needed to diagnose a failed attempt.

## Materials

Start with the [offline Stage 5 companion](../../../../labs/ticket-api/reliability/README.md) for this lesson’s runnable fixture and worked check. The downloads below are original references; any service-based commands there are not needed for the offline path.

- [notifications_demo.py](resources/01-notifications_demo.py) — Complete runnable demonstration of bounded notification attempts and retained failure context.
- [Run the timeout and retry demonstration](resources/02-Run-the-timeout-and-retry-demonstration.txt) — Commands for executing the demonstration on common local Python installations.
- [External-call boundary checklist](resources/03-External-call-boundary-checklist.txt) — A compact review sheet for notification providers and other external HTTP services.

## Check your understanding

A failed external call has a limit and a traceable outcome.

## Next lesson

Next, assemble the notification workflow and duplicate-request safeguard.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [notifications_demo.py](practice/notifications_demo.py)
