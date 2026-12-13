# 38. Container packaging

[Course index](../../../../README.md)

## Learning objective

Build a minimal application image that runs as a non-root user.

## Materials

Use the [local packaging and lifecycle exercise](../../../../labs/ticket-api/packaging/EXERCISE.md) and [worked solution](../../../../labs/ticket-api/packaging/SOLUTION.md) with the integrated ticket API.

- [Container packaging files](resources/01-Container-packaging-files.txt) — Copyable Dockerfile and build-context exclusions for the demonstrated project layout.
- [Build and package checks](resources/02-Build-and-package-checks.txt) — Repeatable commands for checking the image rather than assuming the build result.

## Check your understanding

The API has a smaller, non-root runtime package.

## Next lesson

Next, separate deployable settings from confidential values.
