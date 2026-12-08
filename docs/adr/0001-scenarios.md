# ADR 0001 · Declarative scenarios

Status: accepted for the initial design.

User-authored Markdown is authoritative. Generate a draft for explicitly supported expectations and use a reviewed declarative plan as the input to execution. The plan cites exact requirement text and declares arguments, fixtures, and allowed assertions. Unclear prose stays unresolved until the user clarifies it or explicitly approves an expectation supported by the original text. Changes to expected behavior belong in the user-authored requirements file.

This keeps verification reproducible and provides a route for assisted scenario authoring later. Automatic interpretation of unrestricted prose is an open product decision. The MVP must show unresolved scope in its coverage and verdict.
