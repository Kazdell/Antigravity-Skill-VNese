---
trigger: glob
glob: "**/*.{yaml,yml,dockerfile,tf,sh,ps1,bat,ini,conf,toml}"
---

# INFRASTRUCTURE & DOCKER

- **IaC & Scripts**: Định nghĩa hạ tầng bằng code (Terraform/YAML); truyền secrets qua env vars (cấm hardcode DB password/credentials); scripts (`sh`/`ps1`) tránh hardcode path tuyệt đối.
- **Docker**: Multi-stage builds (tách build vs runtime), Alpine/distroless base images, chạy container bằng `non-root` user.
