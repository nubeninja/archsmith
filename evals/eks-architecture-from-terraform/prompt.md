---
tags: [archsmith]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Our Terraform (in this repo, summarised here) creates: a VPC with three availability zones, each with a public and a private subnet; an internet-facing Application Load Balancer in the public subnets; an EKS cluster with two managed node groups in the private subnets; an Aurora PostgreSQL cluster (Multi-AZ) in the private subnets; and one NAT gateway per AZ. Draw the architecture as a draw.io diagram we can drop into our design doc.
