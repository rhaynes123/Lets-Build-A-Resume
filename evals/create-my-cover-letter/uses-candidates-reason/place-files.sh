#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
# The person has already done the one-time setup (PyYAML in the skills' venv).
python3 -m venv ~/.venvs/lets-build-a-resume
~/.venvs/lets-build-a-resume/bin/pip install -q pyyaml
