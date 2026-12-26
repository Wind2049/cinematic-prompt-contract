# Contributing

Thank you for improving this project. Focus on useful, reviewable changes rather than contribution volume.

## Reports

Open a non-sensitive issue at [cinematic-prompt-contract issues](https://github.com/Wind2049/cinematic-prompt-contract/issues). Include the commit or release, operating system and Python version, an exact command, a minimal reproducible synthetic example, expected behavior and actual behavior. Search existing issues first; use one issue per distinct bug or feature. Use a fictional JSON brief and text-only synthetic reference labels. Never include private scripts, actual reference images, identity data, unpublished project names, keys or provider configuration. For security concerns follow [SECURITY.md](SECURITY.md).

## Development

Use Python 3.9+ and a separate checkout. Prefer a currently supported Python for daily use; the minimum version is a compatibility target. From the repository root:

```sh
python3 skills/cinematic-prompt-contract/scripts/compile_prompt.py validate skills/cinematic-prompt-contract/assets/railway-station.json
python3 skills/cinematic-prompt-contract/scripts/compile_prompt.py compile skills/cinematic-prompt-contract/assets/railway-station.json
python3 -B -m unittest discover -s tests -v
```

Correct structured shot framing and aspect ratio, unique reference ownership, explicit preservation constraints, and one coherent prompt without duplicated enhancements. Add a focused regression test for each changed behavior. Keep pull requests small, explain the reason and limitations, and record the actual test command and result. Review changes to interfaces or safety boundaries explicitly. Never treat a passing test as proof of an untested provider or platform.

## Pre-publication checks

Review the staged diff and verify that every included file belongs in the public repository. If Gitleaks is installed from its [official distribution](https://github.com/gitleaks/gitleaks), run these locally in the dedicated public checkout:

```sh
gitleaks git --redact=100 --exit-code 1 .
gitleaks dir --redact=100 --exit-code 1 .
```

Resolve findings before pushing, revoke or rotate any accidentally exposed secret, and do not publish raw scan reports. These scans are defense in depth, not proof that a repository contains no sensitive information. Do not run them across unrelated directories or credential stores. Contributions are under the repository's MIT license.
