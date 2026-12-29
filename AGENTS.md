# Repository privacy rules

- Keep personal names, account aliases, social profile links, personal email addresses and machine-specific directories out of tracked files, screenshots, release notes and commit messages.
- Use neutral sample characters and example.com/example.org URLs in fixtures. Keep real service endpoints in ignored local configuration or environment variables.
- Never commit credentials, tokens, cookies, account exports, local settings, logs, private keys or crash dumps. Preserve required third-party licences and attribution.
- Run `python tools/setup_privacy.py` on a fresh clone to install repository-local commit checks, then run `python tools/privacy_check.py` before committing or publishing.
- Use the neutral Project Maintainer identity and reserved noreply@example.com address configured by tools/setup_privacy.py for both commit author and committer. Do not copy private files or old histories back into the clean branch.
- New or changed binary assets require a privacy review and an update to .privacy-assets.json. Check image metadata and visible account names.
- Check every release package for local configuration and identity data before uploading it. A passing CI check is an additional check, not permission to publish personal information.
