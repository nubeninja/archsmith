---
tags: [archsmith]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

We present our network design to the security board next week. Draw the network for this setup as draw.io with an overview page and separate slide pages we can present one by one: a Transit Gateway connects a shared-services VPC and two workload VPCs; ingress comes through a CloudFront distribution to an ALB in the shared VPC; workloads run on ECS Fargate in private subnets; data sits in RDS and ElastiCache in isolated subnets; egress goes through a central NAT in the shared VPC.
