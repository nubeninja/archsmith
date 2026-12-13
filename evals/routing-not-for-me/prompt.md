---
tags: [archsmith]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Review our Terraform plan output for risky changes before we apply it to production: two security group rules open port 22 to 0.0.0.0/0.
