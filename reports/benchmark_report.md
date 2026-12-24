# LLM inference benchmark report

This report is generated only from append-only JSONL measurements.
It is a local systems benchmark, not a production serving claim.

- Raw records: 90
- Warm-up records excluded from statistics: 20
- Failed measured runs: 0

## Groups

### context-length-apple / mlx / Qwen/Qwen3-8B / 4 bit / ctx-128

- Successful measured runs: 10
- Memory label: MLX allocator memory on unified memory (not dedicated VRAM)
- Median TTFT (ms): 55.1779 (n=10)
- Median client decode (tokens/s): 108.3025 (n=10)
- Median end-to-end latency (ms): 656.0112 (n=10)
- Median peak backend memory (bytes): 5104184012.0000 (n=10)
- Run IDs: 6ad3a3e55b134872b840a42c87bbd3f9, 41de071e42f6403c9a5cfa23056b14ec, 4b122e25cab845abbe2cfe4da9130844, 140a084e5db5443ca7f27cb175a4efe2, 0e764747847742a485fa3046f62879a4, ce5fccadc42842b288f7db9f0f76b50a, ee745542de134d508e643415e68512ed, 9bab25f479f14415a67a9bf2779d32ec, 88cbb340d2fb44699605cdd8bd2a8293, 7fc7b1e88d7d4dfea9683080570a5c15

### context-length-apple / mlx / Qwen/Qwen3-8B / 4 bit / ctx-2048

- Successful measured runs: 10
- Memory label: MLX allocator memory on unified memory (not dedicated VRAM)
- Median TTFT (ms): 636.3691 (n=10)
- Median client decode (tokens/s): 100.4935 (n=10)
- Median end-to-end latency (ms): 1360.5498 (n=10)
- Median peak backend memory (bytes): 5609523252.0000 (n=10)
- Run IDs: b0bba875e1644a84bd24a63222d75b91, 91c0f7a28f1e483a8bce2678a0a6b901, 888ae10c4ac84060843a0474c6825526, ee37ba18b8ef488196294f907960aa6e, d582e8a07c8d45a78d00a75048015755, 9afa2f93ded843baa639b2e1f6697dab, 6610894c06134da594ac8426e1977529, 69c27045c4e34575ae84b7aaf8b8a11d, bff535371df7481381020e512aa3fe6b, 477e91e8d2a54b14ba22a4c1bde4e0be

### context-length-apple / mlx / Qwen/Qwen3-8B / 4 bit / ctx-8192

- Successful measured runs: 10
- Memory label: MLX allocator memory on unified memory (not dedicated VRAM)
- Median TTFT (ms): 3033.0530 (n=10)
- Median client decode (tokens/s): 85.2639 (n=10)
- Median end-to-end latency (ms): 3866.5301 (n=10)
- Median peak backend memory (bytes): 6469478440.0000 (n=10)
- Run IDs: cd54ac60b99e47d38dc06f7eb47b3a7e, d52cea7644c94b65807ebdfcb70e9239, 2b86f9d662a64824884312fcb46e4246, afe6fe55f00049bda5d2ce93e64b3191, 3889b754ab0d49b396ce5281f95d19f8, a5d1aed473aa4f6c96ede97acea6b031, 11cecb99dde54be79ce39fd74d74dde6, 3834a9c3d04b4bf8826fff0fff3459d1, 4fa0fe495bae4f719875db7e169740af, 430e4dfaccff416d82783c2919200549

### quantisation-apple / mlx / Qwen/Qwen3-8B / 4 bit / ctx-2048

- Successful measured runs: 10
- Memory label: MLX allocator memory on unified memory (not dedicated VRAM)
- Median TTFT (ms): 625.3184 (n=10)
- Median client decode (tokens/s): 100.6526 (n=10)
- Median end-to-end latency (ms): 1341.0673 (n=10)
- Median peak backend memory (bytes): 5609523248.0000 (n=10)
- Run IDs: 6bb582a3a46c4c20926e5803520383fd, ba727acf46d64825bd72ee719320b74c, 72352a339c5f4dceb204728ea3d3c083, 14679a8aaff9420db1f70eafe36ba4c6, 7e3fb457b9604645ab0742b16588d13a, 132fdabca75c416ab0998db26576cfd7, a15faed15f734b7593eb4da426bd5c2d, 7e2d1dfe88114cc2a1fcf82f0fd08801, 847de874b2b94497acd41ba79315eec7, 4d1a350cc29942ae8d08942a16b1595e

### quantisation-apple / mlx / Qwen/Qwen3-8B / 8 bit / ctx-2048

- Successful measured runs: 10
- Memory label: MLX allocator memory on unified memory (not dedicated VRAM)
- Median TTFT (ms): 561.6287 (n=10)
- Median client decode (tokens/s): 59.4935 (n=10)
- Median end-to-end latency (ms): 1703.5539 (n=10)
- Median peak backend memory (bytes): 9704736816.0000 (n=10)
- Run IDs: 62abb02eb9484adbb6142ec29662af00, bbb50af3d89d4278945f9e62e557b1f1, 3b2e4387a5bc4598826b323ae84f067c, 6dab8341c738410a8059930ed3017a43, c4b05383ba3d4568a723aaf9084f2c72, 08558c41060643d0a6717ec35cd45086, ff3dd3cac2514f869c5892083886d5a8, fc59b69bbc714f4ab9123eba3c586362, 67507da0cab7407e88213cd095a715e2, a2e935a6c5d841839cf09ce33c274c93

### quantisation-apple / mlx / Qwen/Qwen3-8B / 16 bit / ctx-2048

- Successful measured runs: 10
- Memory label: MLX allocator memory on unified memory (not dedicated VRAM)
- Median TTFT (ms): 577.4459 (n=10)
- Median client decode (tokens/s): 32.6236 (n=10)
- Median end-to-end latency (ms): 2659.3737 (n=10)
- Median peak backend memory (bytes): 17571809316.0000 (n=10)
- Run IDs: 6620b5245c1244988dca04608b8532bb, 704d820325154f2a82868ce6624f1b2b, 6c442ecd1d404de8860b9c8ac0f88330, 465f40891f044b14a3dcf9eff7c8774e, 0216598e4cd44217994a7db4890da35f, 0335c401f5af40e5bb11d9b6781b9dbb, 3f1aa2a53a6f4705a5e07d165ea82901, fc8f1c401d4e4cfaa9e38a2dc902d241, bb5d7fbac2ce480aa82e2d91e9ce6c4d, e1d362528e3a4ca0a696acb5ac9f7098

### smoke-apple / mlx / Qwen/Qwen2.5-1.5B-Instruct / 4 bit / smoke-128

- Successful measured runs: 2
- Memory label: MLX allocator memory on unified memory (not dedicated VRAM)
- Median TTFT (ms): 17.0496 (n=2)
- Median client decode (tokens/s): 369.4212 (n=2)
- Median end-to-end latency (ms): 100.9815 (n=2)
- Median peak backend memory (bytes): 1253224204.0000 (n=2)
- Run IDs: e41c8470599243b0afb3cdab14c0fa79, 894b8fe369ff498d857765d8f3623769

### smoke-cpu / cpu / Qwen/Qwen2.5-1.5B-Instruct / 16 bit / smoke-128

- Successful measured runs: 2
- Memory label: Process RSS on host RAM
- Median TTFT (ms): 14356.2963 (n=2)
- Median client decode (tokens/s): 2.1748 (n=2)
- Median end-to-end latency (ms): 28611.7174 (n=2)
- Median peak backend memory (bytes): unavailable
- Run IDs: 97e59dc8707c4d8fa4532acb315e28d3, fba3aac6b7204f8b991d69da3a5b7bf2

### smoke-cuda / transformers / Qwen/Qwen2.5-1.5B-Instruct / 16 bit / smoke-128

- Successful measured runs: 2
- Memory label: CUDA allocated/reserved memory (device VRAM)
- Median TTFT (ms): 135.1195 (n=2)
- Median client decode (tokens/s): 18.1143 (n=2)
- Median end-to-end latency (ms): 1865.0768 (n=2)
- Median peak backend memory (bytes): 3108050432.0000 (n=2)
- Run IDs: 16b053b5d51d4f399010074317f36360, 81fa7bdbfbb74336b110119bb283e907

### smoke-cuda-8b-int8 / transformers / Qwen/Qwen3-8B / 8 bit / smoke-128

- Successful measured runs: 2
- Memory label: CUDA allocated/reserved memory (device VRAM)
- Median TTFT (ms): 331.2440 (n=2)
- Median client decode (tokens/s): 4.3132 (n=2)
- Median end-to-end latency (ms): 7522.3244 (n=2)
- Median peak backend memory (bytes): 9621689344.0000 (n=2)
- Run IDs: 46f7eb9273f2408e890b3a5edeba3083, ea914fd3258d4575bbcb9f9a32cbb63e

### smoke-cuda-8b-nf4 / transformers / Qwen/Qwen3-8B / 4 bit / smoke-128

- Successful measured runs: 2
- Memory label: CUDA allocated/reserved memory (device VRAM)
- Median TTFT (ms): 777.0573 (n=2)
- Median client decode (tokens/s): 9.0122 (n=2)
- Median end-to-end latency (ms): 4218.1054 (n=2)
- Median peak backend memory (bytes): 6232936448.0000 (n=2)
- Run IDs: 2ef8c269ee1b4e919a1f81a4040b15d2, 93a592f7f8f443b985758fb8e0443eb9

## Recommendations

### context-length-apple

- Best responsiveness in this experiment: Qwen/Qwen3-8B 4 bit, ctx-128, median TTFT 55.1779 ms. Evidence run IDs: 6ad3a3e55b134872b840a42c87bbd3f9, 41de071e42f6403c9a5cfa23056b14ec, 4b122e25cab845abbe2cfe4da9130844, 140a084e5db5443ca7f27cb175a4efe2, 0e764747847742a485fa3046f62879a4, ce5fccadc42842b288f7db9f0f76b50a, ee745542de134d508e643415e68512ed, 9bab25f479f14415a67a9bf2779d32ec, 88cbb340d2fb44699605cdd8bd2a8293, 7fc7b1e88d7d4dfea9683080570a5c15.
- Best memory efficiency in this experiment: Qwen/Qwen3-8B 4 bit, ctx-128, median peak backend memory 5104184012 bytes. Evidence run IDs: 6ad3a3e55b134872b840a42c87bbd3f9, 41de071e42f6403c9a5cfa23056b14ec, 4b122e25cab845abbe2cfe4da9130844, 140a084e5db5443ca7f27cb175a4efe2, 0e764747847742a485fa3046f62879a4, ce5fccadc42842b288f7db9f0f76b50a, ee745542de134d508e643415e68512ed, 9bab25f479f14415a67a9bf2779d32ec, 88cbb340d2fb44699605cdd8bd2a8293, 7fc7b1e88d7d4dfea9683080570a5c15.
- Highest client decode throughput in this experiment: Qwen/Qwen3-8B 4 bit, ctx-128, median client decode 108.3025 tokens/s. Evidence run IDs: 6ad3a3e55b134872b840a42c87bbd3f9, 41de071e42f6403c9a5cfa23056b14ec, 4b122e25cab845abbe2cfe4da9130844, 140a084e5db5443ca7f27cb175a4efe2, 0e764747847742a485fa3046f62879a4, ce5fccadc42842b288f7db9f0f76b50a, ee745542de134d508e643415e68512ed, 9bab25f479f14415a67a9bf2779d32ec, 88cbb340d2fb44699605cdd8bd2a8293, 7fc7b1e88d7d4dfea9683080570a5c15.

### quantisation-apple

- Best responsiveness in this experiment: Qwen/Qwen3-8B 8 bit, ctx-2048, median TTFT 561.6287 ms. Evidence run IDs: 62abb02eb9484adbb6142ec29662af00, bbb50af3d89d4278945f9e62e557b1f1, 3b2e4387a5bc4598826b323ae84f067c, 6dab8341c738410a8059930ed3017a43, c4b05383ba3d4568a723aaf9084f2c72, 08558c41060643d0a6717ec35cd45086, ff3dd3cac2514f869c5892083886d5a8, fc59b69bbc714f4ab9123eba3c586362, 67507da0cab7407e88213cd095a715e2, a2e935a6c5d841839cf09ce33c274c93.
- Best memory efficiency in this experiment: Qwen/Qwen3-8B 4 bit, ctx-2048, median peak backend memory 5609523248 bytes. Evidence run IDs: 6bb582a3a46c4c20926e5803520383fd, ba727acf46d64825bd72ee719320b74c, 72352a339c5f4dceb204728ea3d3c083, 14679a8aaff9420db1f70eafe36ba4c6, 7e3fb457b9604645ab0742b16588d13a, 132fdabca75c416ab0998db26576cfd7, a15faed15f734b7593eb4da426bd5c2d, 7e2d1dfe88114cc2a1fcf82f0fd08801, 847de874b2b94497acd41ba79315eec7, 4d1a350cc29942ae8d08942a16b1595e.
- Highest client decode throughput in this experiment: Qwen/Qwen3-8B 4 bit, ctx-2048, median client decode 100.6526 tokens/s. Evidence run IDs: 6bb582a3a46c4c20926e5803520383fd, ba727acf46d64825bd72ee719320b74c, 72352a339c5f4dceb204728ea3d3c083, 14679a8aaff9420db1f70eafe36ba4c6, 7e3fb457b9604645ab0742b16588d13a, 132fdabca75c416ab0998db26576cfd7, a15faed15f734b7593eb4da426bd5c2d, 7e2d1dfe88114cc2a1fcf82f0fd08801, 847de874b2b94497acd41ba79315eec7, 4d1a350cc29942ae8d08942a16b1595e.

- These recommendations apply only to the measured host, runtime and workload. They are not a universal hardware ranking. Smoke runs are excluded because they use a smaller model and a shorter output cap.

## Figures

### quantisation decode mlx

![quantisation_decode_mlx](figures/quantisation_decode_mlx.png)

### quantisation memory mlx

![quantisation_memory_mlx](figures/quantisation_memory_mlx.png)

### context ttft mlx

![context_ttft_mlx](figures/context_ttft_mlx.png)

### context e2e mlx

![context_e2e_mlx](figures/context_e2e_mlx.png)

### latency distribution

![latency_distribution](figures/latency_distribution.png)


## Limitations

- Apple unified memory, CUDA VRAM, ROCm memory and CPU RSS are not interchangeable.
- MLX 4-bit and bitsandbytes 4-bit are implementation-specific and only indicatively comparable.
- Ten measured runs do not support production tail-latency claims.
- Prefill throughput is reported only when the runtime exposes a defensible prompt interval.
- A backend is hardware-validated only when this report contains successful measured records from it.
- ROCm and vLLM remain pending unless those backends appear in the raw records.

Backends present in raw records: cpu, mlx, transformers.
