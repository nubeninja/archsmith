---
tags: [archsmith]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Make a draw.io diagram of our delivery pipeline for the platform review. GitHub Actions runs lint and tests on every pull request; on merge to main it builds a container image, pushes it to Amazon ECR and deploys to the staging EKS cluster with Helm; a manual approval in the "production" environment then deploys the same image to the production cluster. The workflows authenticate to AWS with OIDC, no stored keys.
