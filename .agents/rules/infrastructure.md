---
trigger: glob
glob: "**/*.{yaml,yml,dockerfile,tf,sh,ps1,bat,ini,conf,toml}"
---

# INFRASTRUCTURE & DOCKER

- **IaC/Scripts**: Define infra as code (Terraform/YAML); pass secrets via env vars (never hardcode credentials); avoid absolute paths in `sh`/`ps1`.
- **Docker**: Multi-stage builds (build vs runtime), Alpine/distroless base, run as `non-root` user.
