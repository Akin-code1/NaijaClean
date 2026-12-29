# Security

Security fixes target the latest 0.x release. Report suspected vulnerabilities privately using GitHub's **Report a vulnerability** when enabled, otherwise contact [the maintainer](https://github.com/Akin-code1) privately. Request a private channel without disclosing details publicly. Include versions, synthetic reproduction and impact. Do not send customer files, credentials or identifiers.

Treat input as untrusted. Use file size and process memory limits for public services. The library never evaluates cell expressions. Cleaned CSV deliberately retains original text, including potential spreadsheet formulas. Import all columns as text with formula evaluation disabled. Never open untrusted CSV directly in a spreadsheet. Reports expose headers, counts and types. Store outputs with appropriate access controls.
