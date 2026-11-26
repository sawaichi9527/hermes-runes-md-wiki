---
status: draft
quality: agent-drafted
created: 2026-09-11
proposer: secretary
approved: false
---

## Strix Halo native LLM 推理選型

Metadata:
- domain: local-infra
- hardware: Ryzen AI Max+ 395 (gfx1151 / RDNA 3.5)
- source: native memory entry (secretary profile)

Summary:
native compiled llama.cpp 在 Strix Halo 上的最優後端是 Vulkan（RADV），非 ROCm/HIP。

Evidence / Source Notes:
- ROCm 7.x 在 gfx1151 為 regression，GGUF 載入有問題。
- Vulkan 不碰 HSA_OVERRIDE、標準 Mesa 即可，pp/tg 皆領先 ROCm/HIP。
- 使用者認知與實測結果均支持 Vulkan。

Open Questions:
- 不同 GGUF 量化（q4_k_m vs q5_q6）在 Vulkan 上的相對表現。
