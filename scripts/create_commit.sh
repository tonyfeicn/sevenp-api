#!/usr/bin/env sh
# Create a git repo and commit the current workspace changes.
# Run this locally where `git` is available.

set -e

if [ ! -d .git ]; then
  git init
  git checkout -b main || true
fi

git add .

git commit -m "Initial 7P API: auth, rate limiting, validation, tests, deployment and docs"

echo "Committed changes to local git repository." 
