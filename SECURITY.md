# Security Policy

## Supported Versions

| Version | Supported |
|---|---|
| `2.x` (`main`) | Yes |

## Deployment Hardening Notes

- Always set a strong random `SECRET_KEY` and override `DEMO_AUTHORITY_PASSWORD` via environment variables before deploying beyond local demonstration.
- Restrict `CORS_ORIGINS` to trusted frontend origins in production.
- Never commit `.env`, private keys, or SQLite `.db` files containing personal data.

## Reporting a Vulnerability

Please do not open a public issue for security vulnerabilities. Report concerns privately via GitHub Security Advisories or by contacting the repository maintainer (`husain-saifee`) directly with steps to reproduce.
