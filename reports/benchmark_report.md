# LLM inference benchmark report

This report is generated only from append-only JSONL measurements.
It is a local systems benchmark, not a production serving claim.

- Raw records: 452
- Warm-up records excluded from statistics: 46
- Failed measured runs: 30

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

### context-length-apple-completion / mlx / Qwen/Qwen3-8B / 4 bit / ctx-128

- Successful measured runs: 30
- Memory label: MLX allocator memory on unified memory (not dedicated VRAM)
- Median TTFT (ms): 55.2020 (n=30)
- Median client decode (tokens/s): 109.4965 (n=30)
- Median end-to-end latency (ms): 650.3504 (n=30)
- Median peak backend memory (bytes): 5104184012.0000 (n=30)
- Run IDs: 95bcd2e19b534a3da32a9fe1e55a0bf5, ce053c9f2100403395c06d7d6fd92d86, 8e2fd2d7461d497399becf4cbdc5d0e0, 7d80f87ba4864f7090a369b1e528057a, ec8ff17df8a547428688375d67df7b54, ebf80dccb63843cca7031b9d5885a925, e4465c16599342f8ba954b87e4499ea9, 40bd6a2355fa4d6ea4d5cef8d3e8b80b, f006d8ef59d6421d8558c6d22951c47e, fd00fd0ee6ea47a6bcdde470a7391aad, 4acca921ee7f45288d7302dcd371ce81, a1858ec9c5f74537af20758c35a75779, 566532bdd9d140c9b96ac67157667dad, 96af64eebb94454f9f2e7171c4b3d626, 11dda61338a5475caeae5634b0c129d7, d86aac57bcef4a8cb0be6290f0c8ab12, cc5eb9ef4b4446368a8acb0a967eb3df, 8c92680ca7d44158ab91e793537dec0e, 8717b1275e764bc9acf3dd3a437471db, 670b8d31a060413984a92d1e93481ff5, 7a1318fd718546a38a24fd294cc0d91c, 7c8da945cb4149b2b041868bf0c2c577, 4c876683cf69489fbfa0bdc379b79e88, e088fc2dc8bb46a5b12e7772cb67a943, 9c685c511b974bd091d4b1f52fe36e10, 99b277b80a7d415d9c3bf5b820ecca7b, 7d1c2b84400f4362835f55eef3c83422, 39e8af7a25c84100998719b04b996470, 2f74397e588b4a7cb1f08e1a52fca0ae, 19e9f7d00bf743f499da90532289651a

### context-length-apple-completion / mlx / Qwen/Qwen3-8B / 4 bit / ctx-2048

- Successful measured runs: 30
- Memory label: MLX allocator memory on unified memory (not dedicated VRAM)
- Median TTFT (ms): 550.3723 (n=30)
- Median client decode (tokens/s): 101.5713 (n=30)
- Median end-to-end latency (ms): 1259.5943 (n=30)
- Median peak backend memory (bytes): 5609523252.0000 (n=30)
- Run IDs: aa0a9ec534d54240bed7f4d514901ec6, b1d604a13f0e48748f16d4809a71560d, bf2bd573620c49ef90c94cb05dfff29e, 74784e22918742d9998ecb8b42874812, 1c36483c6b2e47e3af1268e8d146793b, ad9259478aff46e8b73b3d48599c3b6b, 1e599a2a48964f489652db6afc366a4e, 6fda67b9d6144a6f92906bcc6bfb8342, c1b4c05f814242c3acda83faa2451d17, 1317e03259d44576b30370cd97556e8b, 291027b89f0e477ab6ca0d5b034ec968, 98b455b6ab7244c6a58bb71f79b15d90, 6a25ae6e6a334fe18295e7aded9185fa, 1166650b640d4dc0b257cb69a9cb168b, c5cca5ee8b8843b0b38c4535a9d294f7, c12feec33d8b4a2095a779a14ae31daa, 75c0ca23242845bab877465430c404a8, ecd5e1b970a948f28ccde9a67ef230dc, 2a83cdf4cf834878aee6f13caa2190e5, e959eff8df3d43cb94fda8d8bab12882, f74ea654238e40ba8b289aa40ea068cd, 11c7cf81045d491a8b5fd4abbddb523d, da6122ee6c3f43d7a59154f7888598b8, d0e18f1b6f3f4dc78ca41a244897d043, 7e43f25c689646259221105e8a999921, c27d433f232b4f508bba6b16673906c6, f92cc4cb223349aeb63e55b82afa954a, 52ff90a2ac8a45f0986e6a8827c7be24, 5f7488eb45994a86b078595793742a00, f54b8294fef148eaa6ba16940f3d82ea

### context-length-apple-completion / mlx / Qwen/Qwen3-8B / 4 bit / ctx-8192

- Successful measured runs: 30
- Memory label: MLX allocator memory on unified memory (not dedicated VRAM)
- Median TTFT (ms): 2751.3849 (n=30)
- Median client decode (tokens/s): 85.7574 (n=30)
- Median end-to-end latency (ms): 3580.2738 (n=30)
- Median peak backend memory (bytes): 6469478440.0000 (n=30)
- Run IDs: 30ee6a3f53e243f3acd967441657f600, 508ddc9a18244f4f9770ef0c29bf0ce9, 0ac4152bc4a746eb9d741065cddcab86, 580b0f73c6f94402a09a49e15ffa637b, 9c2d591128b84eb8beeb6e483e93ff9a, e624652031034599b1a1595676c68429, 1315f689667c4c30967229087565293e, 568825e9266a4380a89f163ebda785d5, ef9fe396edb8457f964e255362e24686, ffd42fdee34845d1a8375253ab0c4349, 88e495505ca14c25be5edbd6b339e352, 6d32af6642be422abed2d94634c90914, aac6984b4e064f07bab581ed1f74b39b, 4bb7ce33e0184068aff5e42c6993911c, 51b652f91f8a409e81c3cb1878db9e37, 4fb405f206654bad8a1cbbbeb7d11064, fc01a7ec58314d85b0e1f6af2ba4bd7c, 420f938bb7fb4838bc19a92e2e6d8455, 96a64ce785124de4b023ba8d40221943, cf864475cc6f41d9a5ebf8c2f51dc263, 871ad65bb61341cf97f593651575dfc7, d656348555114e5f985f2ef8dda4303e, d2256d32ae5d4bfe85815f5914fec30b, 7a1f789dd27f4e01b384069012778793, 585656a92299438fbef949257eefe098, df348fa6b8054cefaac347cc4102eb84, 2b00889e9ecb4638958e4065d0917e26, c9fc53291bda4e6384f0f1e52c701ed9, d3ee13a0ad2e43c997f49acc7381bbe4, 61775fddecab4ff28f529c5accfd3d0a

### context-length-cuda / transformers / Qwen/Qwen3-8B / 4 bit / ctx-128

- Successful measured runs: 30
- Memory label: CUDA allocated/reserved memory (device VRAM)
- Median TTFT (ms): 676.0111 (n=30)
- Median client decode (tokens/s): 1.7782 (n=30)
- Median end-to-end latency (ms): 49610.4669 (n=30)
- Median peak backend memory (bytes): 6141319168.0000 (n=30)
- Run IDs: 4616a0b047524700bc5bd0522841ec6f, ada3993733104832b5a204465783a1a2, ebe49d1c6eef440cad2015d3676d9b01, 543ac6c7484b45018f40523c14b78a74, 7a4813a37a9c4aa2b966843883f848df, 07071ac1f2164703be012368a23705a3, fcae4f305116406195c2c59d4e94811d, ca3a7d2c93884210a8fd62cd99f1551f, 189b86ebb2f74a7c9349feacf3d92720, d90088979f254403bc6155416109cbaf, 7273a6c626a141cf8f58388341a74284, 25e3609017fe47cea51bd4becec57e92, 65832729808d4dbaabdc7834656bc26d, 9167fa1170c74ea29f4e9d5e3b643f78, b33dac176f964c768edd590990939495, c65fcd0437ef405c8cb43555fd2efe4f, 437d5b576c714f7690d30c723c09b785, cbe59472e335431c96da3e042f901e27, ff9769276a6a4f20952262da5816b937, 0d836dfe16304d40bf78064cee113ed0, dc3b769aecc64c8f824ad6d4b48e79f5, c189fbb55058493b902120532b60e059, 2241a1c5e9de4f82bc3ae55a3a3ae9f5, 3f53ad8c0ba74487afcb7fcae5a5566a, 346eea99e6704c27acaa0dc22f92b1a6, 836c56259a7d4166adc1d239956e4c4f, e7e03399361a4e5cb98f9a4cce1b4c95, 96b69879ee654b0ab8c13561a3eb1904, 19c182713b0c45da9006cf425c82decb, a25169b6ef75492c8a531f058df7e2ec

### context-length-cuda / transformers / Qwen/Qwen3-8B / 4 bit / ctx-2048

- Successful measured runs: 30
- Memory label: CUDA allocated/reserved memory (device VRAM)
- Median TTFT (ms): 2833.2323 (n=30)
- Median client decode (tokens/s): 1.8438 (n=30)
- Median end-to-end latency (ms): 41893.8135 (n=30)
- Median peak backend memory (bytes): 7842763264.0000 (n=30)
- Run IDs: 50851668004947a5b97b916db4396b29, 3fa60369d2c34961ad8c0d43553b5009, 9171c3e95c38446f872192de71b99410, f25e49acca61492ab43ff4b2328e19ee, e61994f8b9b345b58f2babca1d0c0ae8, ce99b3f19f18425e9c69450d8f7d79c1, f8a41461723643ef9e5c49752436eb09, d88c41b43c4c40fca0299ccb8e753e6d, c15f9e8d9e7c492094fa804c72175823, 0845b2a50d2b4e5c9ae1dd59177e0725, 1005c8713c444d4cad063ec80406530f, 140d9b6c16cc44e084cff713ff4f7ba6, c72dc30c9970491baf926d9d4871566b, 936e6d4f9f60447eadbe7e4623d444c3, 5c223e89b0ca4e3891667f0cec168080, 63d419b134054b1bb0c8ce808359d7c8, a6a3e6522036403f82928c2cf97ba3c0, f5315a153823423f98d61075ce62ee18, 70e0c1c5f34e4da5b6548b2c540e4566, 34b25dd55e7a4bc3b64850e24978f188, 6dd60109c0bc4ef3b986af67da3a6f00, f8cb562a67874cea9057fe1b8ec0a9c3, 346c5f0337e94f5fa47b023b7f37fc5b, 56f0fb35a9b14936b3730d97f2295a7a, 5c1059f1d7a94b79841886a2389390e2, 1bea4cd5bdb9475d852a920000e09a04, f709c6e6bace4892a080828807633bde, 14c159c4270049e5834b11f9c5ec271f, 97279837da874776a5658ba7ea91017f, 222fd8b807d14461bceb18ca239f797e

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

### quantisation-apple-completion / mlx / Qwen/Qwen3-8B / 4 bit / ctx-2048

- Successful measured runs: 30
- Memory label: MLX allocator memory on unified memory (not dedicated VRAM)
- Median TTFT (ms): 556.9139 (n=30)
- Median client decode (tokens/s): 102.3403 (n=30)
- Median end-to-end latency (ms): 1260.3861 (n=30)
- Median peak backend memory (bytes): 5609523248.0000 (n=30)
- Run IDs: 9842c3a06af941d7bca975ff11553d40, 917fdae36b7f4d089e7af0d6c8a3dd41, 7647edb474eb4feab9253083f4184ccd, 8eb67945119d4d6da6ec5f11c170e90d, 1de520cc8d9a46c2abd664a195bd95cc, da1e59e0279c4888aa45b353d6551fca, 66f9a9204a9540089b05c3b6030d4766, 6bb3d21ada0a470ba620818770951c87, 0cc45bb24d7740f68ce6a5e0b9c3635c, 3f95fcc0f6e44a32b89e7c0d081ae2f2, d5a98339236f47539bf52a4e4463d60a, 8093d0c437b04be48d2409cc233e78a6, e71ae89f750f4d8a898881f73161eb30, 9af824ee57a84b4ea5dcf6ab04e70c1c, 836dfc0f582f40dab42425f3b7eaef53, 74341bb4b6974d449b491457c6cfe8e9, 8a425b2a02634b0cad025a7a2bd0b8bb, 095babe6e81f4440a09e7bb861188983, 1d5f1a6fd2b74d799ddecda40c53adf6, ce4e88a0a9074b0ab06dd9a13da891fb, f41fd2ee87f948619e3f8ac2751415ab, 35bc0e7bff4846e2a50be8f788291241, ef9ec4c719dc4d69a987cff21e9f0bd9, a2d17126159e48f9bc0243f659b04dc0, c33740903d4640db8f6838b8191d1b4d, 29b40f847c0541a9a08eeb981d49091d, 0c057a63ecf4405c8fbaae63dcf8f91e, cb5005f287a14649b4282ad59857eec2, e2c71f4cf77b406fa504e39d1161f523, 607a2882fd91403f94eef2bdef01ce18

### quantisation-apple-completion / mlx / Qwen/Qwen3-8B / 8 bit / ctx-2048

- Successful measured runs: 30
- Memory label: MLX allocator memory on unified memory (not dedicated VRAM)
- Median TTFT (ms): 590.6385 (n=30)
- Median client decode (tokens/s): 60.0161 (n=30)
- Median end-to-end latency (ms): 1727.6322 (n=30)
- Median peak backend memory (bytes): 9704736816.0000 (n=30)
- Run IDs: 547035f964184e249306dd377a31f74e, 1ed4535cf41240debf65be2cf373a57b, 2462f4d1272c41f5baa2a71f9e367efd, 7184aba976e2456e9139617bd937be8b, 2340f450cab84afe8f635b2c51ba40b5, e0ef4b17c5514179b83945bcfe73fbbc, d52ef5e37c0b4234aaea18a160aabf6c, 43587d0aa97d45bb94e5bc1800d9d44a, c429086c2092482bbc71f6fb3989fd65, 4d39ab89214841e8840c07d570000f6e, fd2ee55189104c8fb16521b2c491e839, 0b62910f07184084935364bbe752bd5b, 90f7d1dd5a5346fe8560e72c1028c4b8, 85f7565fed2b4cac9342b6b2c4bf847c, 523a882f4b2c484db394eb9db19b0f67, 310400b3c2834cc0be5a5d20f03e3441, 9d32aad5f8474d9a9cce3102189dc877, 3de299189be147b9b29d485cf9551a3d, 1c00f9ddb666454e8749e762b43614b4, ca92eaf66a86483c9038f3d7f4bef7f0, 20c35a8ecbd546d2b5045c171747bdc3, 901c946ac79347729345205ab5fa55a6, b186eb21a2aa49f6b8fc721a559004a2, 96ac8e451230434f9f3e6311f8af0f74, 5e5423a4b2c94562820643755b7c28bd, e92078d9a72544ad807cdd4ca41d1cb0, 1a9b342ab9a54b599b371226a3fec4e1, 12d084b870934dabaa7340540c01d731, cc2485b9722b4db1836569ad1ba2c300, 52e8767f402742d6918a7b1b25590541

### quantisation-apple-completion / mlx / Qwen/Qwen3-8B / 16 bit / ctx-2048

- Successful measured runs: 30
- Memory label: MLX allocator memory on unified memory (not dedicated VRAM)
- Median TTFT (ms): 562.4793 (n=30)
- Median client decode (tokens/s): 32.6075 (n=30)
- Median end-to-end latency (ms): 2657.5848 (n=30)
- Median peak backend memory (bytes): 17571809316.0000 (n=30)
- Run IDs: 33395116c8bd41ec846733ec9913c8c9, a1b4584601584234af54b537e3489c1b, 4d3ea0b4536a4f59a49cfc27915cb590, 2e6ee014c51a4b388afca41c90038f1f, e3552aa6288f454c82914dc363ceb204, ec405f32736e4d37930ba99c1e9f6636, 9672e69a5ff942e5a7fefcd3dc2deb3a, b5a86efa21304d689c91e55943daffc3, 544ab062e2404d0c8d02363c2b657b0e, b1d853489cab4a07bf5bed4b61eb851c, 848d3dec6c004cd5b09ebc710755271d, 3d5631b2cdb34edd9d15e15b19af0232, 40befce73fb04aef929e1516b8b2c8c6, 9f4b57cb52354d83bbcd06b5d8c3aeb7, 30baf8991a8c4c27abe330d6f0b03197, 3a45e6ebe6834f3e9caeec6d1d9751ab, d267e0957c2f4730b14e57f351fac28d, 6cdda82fe7194384948f191f8294390c, b149fdfd0f3e4f0bb04d12b5866f0794, 204437f8b3664b6c80dd8b0c41e795da, afa0e761edfa40b28ebbd7dd4e354674, 6bcd717ad0ae49a4b9192b9dd4b91304, aa6552c0d47b4ae4af1639253949c984, b4fbed96526c4c40a3e57236610c903e, ef8d522637664d8188aa55a49fc89fc0, b12c12a6c6b54ce2b503df54dd726ff1, 39332eda21f14325973e51b676c12808, f7f18be7f929499c912b452012a41a34, 533541a9a52546869301d0fbdc282a30, 6ecdae588ea34daa8e0d275ba3905dff

### quantisation-cuda-8gb / transformers / Qwen/Qwen3-8B / 4 bit / ctx-2048

- Successful measured runs: 30
- Memory label: CUDA allocated/reserved memory (device VRAM)
- Median TTFT (ms): 2788.9667 (n=30)
- Median client decode (tokens/s): 12.2357 (n=30)
- Median end-to-end latency (ms): 8659.8748 (n=30)
- Median peak backend memory (bytes): 7841686528.0000 (n=30)
- Run IDs: 52b0cf02de424d2caaf6ea012a58a978, c7ba4fc767854c1aa733cd3f471a5939, 024ab9060af54a0182f22cc04b37b59b, 332346e8799744b796b8331c0ce19178, 761482ca6030421cbf00164259df59d9, cadc043f16674582a582b9cdd2849427, 35a21db854544ecf8b45a8012e07c6e2, cd74c00e8373439fa83671d7e775f312, 59682682d79d47c0b48f975305b3923c, d936930697c640dcb37c558cf1fd753e, bc363f3e47f34a7690f2b7ed38e69f5d, 924812055f01423aaa7ccd3ee9bd0f12, 2f91898470ad41dca8a44379c5e51788, 3607e59a532a428b9fcca6001ad236ae, a707c170345241a097654491d3e14a48, 7f6f103fdd7143d4a3630d689697f427, 12b2cbf346514648a0731da830164784, 44f43b00f94542679fca1d734fa5326d, 5b0de324911a4aafab1ac67a237f2d76, 1b6274c54d754ab796610a730919b897, d6eb6571db8646d9aec5004d3a30c6c2, 93e1bea50f06479197f3849881e2fae9, 8e9aaa3836db4ae09454acd7b74afeab, 80ed8c57f0e24045aa2cf32f6447e79d, 118fe2bfe6e54640ac52f907765082bc, edb1c7bd55b9425e86c60cb3092c52b7, 2bae16e2b6eb4633bfcaf9ec98b23172, 587ce30ee4084511a641b1557db061a1, 454c00b0764249c1b646c0c48399e9be, 43dbeb7eed0b4879baac30a50cbb6d12

### quantisation-cuda-8gb / transformers / Qwen/Qwen3-8B / 8 bit / ctx-2048

- Successful measured runs: 30
- Memory label: CUDA allocated/reserved memory (device VRAM)
- Median TTFT (ms): 165375.5474 (n=30)
- Median client decode (tokens/s): 0.3448 (n=30)
- Median end-to-end latency (ms): 365695.8583 (n=30)
- Median peak backend memory (bytes): 11197217792.0000 (n=30)
- Run IDs: 87805814faa9468b9fc2f6ef267b381f, 134e95c27bd94ccb864ae456d053a08e, 5e315d0ff46a46dca98ef2be15307061, 12ac86c9d0fd4916bcb76e4f5e543531, 775875064a744528815c753bae88faca, 576a2525c50f474992116cf0170fddbd, 5209b26d61fc47c286cf26b134510f38, 3a3a411efb7941aaa536bcb5e41493b8, 1cab89aebad144d48c9ad3395e037575, beeb5c05c56c476bb6eb02b333c40454, b2cfb966071a46e0bf2b9ce81d8c2317, 35d6032861394dad9a563e79ce3e5f8f, 788a68f2b8f3429d8720dc43bcca7140, 3101b8fb8064424b8f012914b1a72705, 0371b25b18d844d1a02e1c56e8105254, 3fca972af0d24497bc180b65b51e3ac2, 7072648ba9ee4928862aba846fecbe74, 32e229bec45e446c9a013dffda7a1980, 34515f8c9ac24d72b198b850537a67f8, c753d34dbcff4a97900dba28b77dd3c2, e7ed4d3ebdb04d25b8fcefaf6fa1e3fa, 96254040cb4e4bf2a95664e714756eb0, 7e2b9b6e60404b3bafb2a34c475c6eff, 8f36185f92e74e9da826c35f7c119b97, 645b3eccc26f4dbfa4c61dbd2c8c9305, cee04c7602af4e4ea5b99e802edcf13b, 8d87e531885d4f8da9df360b26600e7d, 41431fe14d794e7ea0b5ac65fc047290, f4269dc802b048699021aa0af5e0217f, 34c83705a36c48f3ac7780d0a65b96ba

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

- Successful measured runs: 4
- Memory label: CUDA allocated/reserved memory (device VRAM)
- Median TTFT (ms): 108.2176 (n=4)
- Median client decode (tokens/s): 18.3955 (n=4)
- Median end-to-end latency (ms): 1759.4388 (n=4)
- Median peak backend memory (bytes): 3108574720.0000 (n=4)
- Run IDs: 16b053b5d51d4f399010074317f36360, 81fa7bdbfbb74336b110119bb283e907, 9fad9a2d89e34ce1a1a674bcae395fda, dec3c385bce8414c95dec56ba2fde01e

### smoke-cuda-8b-int8 / transformers / Qwen/Qwen3-8B / 8 bit / smoke-128

- Successful measured runs: 4
- Memory label: CUDA allocated/reserved memory (device VRAM)
- Median TTFT (ms): 1652.0686 (n=4)
- Median client decode (tokens/s): 2.4295 (n=4)
- Median end-to-end latency (ms): 29825.5148 (n=4)
- Median peak backend memory (bytes): 9621388800.0000 (n=4)
- Run IDs: 46f7eb9273f2408e890b3a5edeba3083, ea914fd3258d4575bbcb9f9a32cbb63e, 2a3dd804393c4a5688bb07396b2720d3, 9b89ab96ddb945d18df52a8d555ad443

### smoke-cuda-8b-nf4 / transformers / Qwen/Qwen3-8B / 4 bit / smoke-128

- Successful measured runs: 4
- Memory label: CUDA allocated/reserved memory (device VRAM)
- Median TTFT (ms): 729.0804 (n=4)
- Median client decode (tokens/s): 5.3656 (n=4)
- Median end-to-end latency (ms): 11026.1759 (n=4)
- Median peak backend memory (bytes): 6184202240.0000 (n=4)
- Run IDs: 2ef8c269ee1b4e919a1f81a4040b15d2, 93a592f7f8f443b985758fb8e0443eb9, 6a88f131576e4670a1b67f6fccbdc6d1, dc1a3a35d24d486e8b9b93f1de23d5cc

## Recommendations

### context-length-apple

- Best responsiveness in this experiment: Qwen/Qwen3-8B 4 bit, ctx-128, median TTFT 55.1779 ms. Evidence run IDs: 6ad3a3e55b134872b840a42c87bbd3f9, 41de071e42f6403c9a5cfa23056b14ec, 4b122e25cab845abbe2cfe4da9130844, 140a084e5db5443ca7f27cb175a4efe2, 0e764747847742a485fa3046f62879a4, ce5fccadc42842b288f7db9f0f76b50a, ee745542de134d508e643415e68512ed, 9bab25f479f14415a67a9bf2779d32ec, 88cbb340d2fb44699605cdd8bd2a8293, 7fc7b1e88d7d4dfea9683080570a5c15.
- Best memory efficiency in this experiment: Qwen/Qwen3-8B 4 bit, ctx-128, median peak backend memory 5104184012 bytes. Evidence run IDs: 6ad3a3e55b134872b840a42c87bbd3f9, 41de071e42f6403c9a5cfa23056b14ec, 4b122e25cab845abbe2cfe4da9130844, 140a084e5db5443ca7f27cb175a4efe2, 0e764747847742a485fa3046f62879a4, ce5fccadc42842b288f7db9f0f76b50a, ee745542de134d508e643415e68512ed, 9bab25f479f14415a67a9bf2779d32ec, 88cbb340d2fb44699605cdd8bd2a8293, 7fc7b1e88d7d4dfea9683080570a5c15.
- Highest client decode throughput in this experiment: Qwen/Qwen3-8B 4 bit, ctx-128, median client decode 108.3025 tokens/s. Evidence run IDs: 6ad3a3e55b134872b840a42c87bbd3f9, 41de071e42f6403c9a5cfa23056b14ec, 4b122e25cab845abbe2cfe4da9130844, 140a084e5db5443ca7f27cb175a4efe2, 0e764747847742a485fa3046f62879a4, ce5fccadc42842b288f7db9f0f76b50a, ee745542de134d508e643415e68512ed, 9bab25f479f14415a67a9bf2779d32ec, 88cbb340d2fb44699605cdd8bd2a8293, 7fc7b1e88d7d4dfea9683080570a5c15.

### context-length-apple-completion

- Best responsiveness in this experiment: Qwen/Qwen3-8B 4 bit, ctx-128, median TTFT 55.2020 ms. Evidence run IDs: 95bcd2e19b534a3da32a9fe1e55a0bf5, ce053c9f2100403395c06d7d6fd92d86, 8e2fd2d7461d497399becf4cbdc5d0e0, 7d80f87ba4864f7090a369b1e528057a, ec8ff17df8a547428688375d67df7b54, ebf80dccb63843cca7031b9d5885a925, e4465c16599342f8ba954b87e4499ea9, 40bd6a2355fa4d6ea4d5cef8d3e8b80b, f006d8ef59d6421d8558c6d22951c47e, fd00fd0ee6ea47a6bcdde470a7391aad, 4acca921ee7f45288d7302dcd371ce81, a1858ec9c5f74537af20758c35a75779, 566532bdd9d140c9b96ac67157667dad, 96af64eebb94454f9f2e7171c4b3d626, 11dda61338a5475caeae5634b0c129d7, d86aac57bcef4a8cb0be6290f0c8ab12, cc5eb9ef4b4446368a8acb0a967eb3df, 8c92680ca7d44158ab91e793537dec0e, 8717b1275e764bc9acf3dd3a437471db, 670b8d31a060413984a92d1e93481ff5, 7a1318fd718546a38a24fd294cc0d91c, 7c8da945cb4149b2b041868bf0c2c577, 4c876683cf69489fbfa0bdc379b79e88, e088fc2dc8bb46a5b12e7772cb67a943, 9c685c511b974bd091d4b1f52fe36e10, 99b277b80a7d415d9c3bf5b820ecca7b, 7d1c2b84400f4362835f55eef3c83422, 39e8af7a25c84100998719b04b996470, 2f74397e588b4a7cb1f08e1a52fca0ae, 19e9f7d00bf743f499da90532289651a.
- Best memory efficiency in this experiment: Qwen/Qwen3-8B 4 bit, ctx-128, median peak backend memory 5104184012 bytes. Evidence run IDs: 95bcd2e19b534a3da32a9fe1e55a0bf5, ce053c9f2100403395c06d7d6fd92d86, 8e2fd2d7461d497399becf4cbdc5d0e0, 7d80f87ba4864f7090a369b1e528057a, ec8ff17df8a547428688375d67df7b54, ebf80dccb63843cca7031b9d5885a925, e4465c16599342f8ba954b87e4499ea9, 40bd6a2355fa4d6ea4d5cef8d3e8b80b, f006d8ef59d6421d8558c6d22951c47e, fd00fd0ee6ea47a6bcdde470a7391aad, 4acca921ee7f45288d7302dcd371ce81, a1858ec9c5f74537af20758c35a75779, 566532bdd9d140c9b96ac67157667dad, 96af64eebb94454f9f2e7171c4b3d626, 11dda61338a5475caeae5634b0c129d7, d86aac57bcef4a8cb0be6290f0c8ab12, cc5eb9ef4b4446368a8acb0a967eb3df, 8c92680ca7d44158ab91e793537dec0e, 8717b1275e764bc9acf3dd3a437471db, 670b8d31a060413984a92d1e93481ff5, 7a1318fd718546a38a24fd294cc0d91c, 7c8da945cb4149b2b041868bf0c2c577, 4c876683cf69489fbfa0bdc379b79e88, e088fc2dc8bb46a5b12e7772cb67a943, 9c685c511b974bd091d4b1f52fe36e10, 99b277b80a7d415d9c3bf5b820ecca7b, 7d1c2b84400f4362835f55eef3c83422, 39e8af7a25c84100998719b04b996470, 2f74397e588b4a7cb1f08e1a52fca0ae, 19e9f7d00bf743f499da90532289651a.
- Highest client decode throughput in this experiment: Qwen/Qwen3-8B 4 bit, ctx-128, median client decode 109.4965 tokens/s. Evidence run IDs: 95bcd2e19b534a3da32a9fe1e55a0bf5, ce053c9f2100403395c06d7d6fd92d86, 8e2fd2d7461d497399becf4cbdc5d0e0, 7d80f87ba4864f7090a369b1e528057a, ec8ff17df8a547428688375d67df7b54, ebf80dccb63843cca7031b9d5885a925, e4465c16599342f8ba954b87e4499ea9, 40bd6a2355fa4d6ea4d5cef8d3e8b80b, f006d8ef59d6421d8558c6d22951c47e, fd00fd0ee6ea47a6bcdde470a7391aad, 4acca921ee7f45288d7302dcd371ce81, a1858ec9c5f74537af20758c35a75779, 566532bdd9d140c9b96ac67157667dad, 96af64eebb94454f9f2e7171c4b3d626, 11dda61338a5475caeae5634b0c129d7, d86aac57bcef4a8cb0be6290f0c8ab12, cc5eb9ef4b4446368a8acb0a967eb3df, 8c92680ca7d44158ab91e793537dec0e, 8717b1275e764bc9acf3dd3a437471db, 670b8d31a060413984a92d1e93481ff5, 7a1318fd718546a38a24fd294cc0d91c, 7c8da945cb4149b2b041868bf0c2c577, 4c876683cf69489fbfa0bdc379b79e88, e088fc2dc8bb46a5b12e7772cb67a943, 9c685c511b974bd091d4b1f52fe36e10, 99b277b80a7d415d9c3bf5b820ecca7b, 7d1c2b84400f4362835f55eef3c83422, 39e8af7a25c84100998719b04b996470, 2f74397e588b4a7cb1f08e1a52fca0ae, 19e9f7d00bf743f499da90532289651a.

### context-length-cuda

- Best responsiveness in this experiment: Qwen/Qwen3-8B 4 bit, ctx-128, median TTFT 676.0111 ms. Evidence run IDs: 4616a0b047524700bc5bd0522841ec6f, ada3993733104832b5a204465783a1a2, ebe49d1c6eef440cad2015d3676d9b01, 543ac6c7484b45018f40523c14b78a74, 7a4813a37a9c4aa2b966843883f848df, 07071ac1f2164703be012368a23705a3, fcae4f305116406195c2c59d4e94811d, ca3a7d2c93884210a8fd62cd99f1551f, 189b86ebb2f74a7c9349feacf3d92720, d90088979f254403bc6155416109cbaf, 7273a6c626a141cf8f58388341a74284, 25e3609017fe47cea51bd4becec57e92, 65832729808d4dbaabdc7834656bc26d, 9167fa1170c74ea29f4e9d5e3b643f78, b33dac176f964c768edd590990939495, c65fcd0437ef405c8cb43555fd2efe4f, 437d5b576c714f7690d30c723c09b785, cbe59472e335431c96da3e042f901e27, ff9769276a6a4f20952262da5816b937, 0d836dfe16304d40bf78064cee113ed0, dc3b769aecc64c8f824ad6d4b48e79f5, c189fbb55058493b902120532b60e059, 2241a1c5e9de4f82bc3ae55a3a3ae9f5, 3f53ad8c0ba74487afcb7fcae5a5566a, 346eea99e6704c27acaa0dc22f92b1a6, 836c56259a7d4166adc1d239956e4c4f, e7e03399361a4e5cb98f9a4cce1b4c95, 96b69879ee654b0ab8c13561a3eb1904, 19c182713b0c45da9006cf425c82decb, a25169b6ef75492c8a531f058df7e2ec.
- Best memory efficiency in this experiment: Qwen/Qwen3-8B 4 bit, ctx-128, median peak backend memory 6141319168 bytes. Evidence run IDs: 4616a0b047524700bc5bd0522841ec6f, ada3993733104832b5a204465783a1a2, ebe49d1c6eef440cad2015d3676d9b01, 543ac6c7484b45018f40523c14b78a74, 7a4813a37a9c4aa2b966843883f848df, 07071ac1f2164703be012368a23705a3, fcae4f305116406195c2c59d4e94811d, ca3a7d2c93884210a8fd62cd99f1551f, 189b86ebb2f74a7c9349feacf3d92720, d90088979f254403bc6155416109cbaf, 7273a6c626a141cf8f58388341a74284, 25e3609017fe47cea51bd4becec57e92, 65832729808d4dbaabdc7834656bc26d, 9167fa1170c74ea29f4e9d5e3b643f78, b33dac176f964c768edd590990939495, c65fcd0437ef405c8cb43555fd2efe4f, 437d5b576c714f7690d30c723c09b785, cbe59472e335431c96da3e042f901e27, ff9769276a6a4f20952262da5816b937, 0d836dfe16304d40bf78064cee113ed0, dc3b769aecc64c8f824ad6d4b48e79f5, c189fbb55058493b902120532b60e059, 2241a1c5e9de4f82bc3ae55a3a3ae9f5, 3f53ad8c0ba74487afcb7fcae5a5566a, 346eea99e6704c27acaa0dc22f92b1a6, 836c56259a7d4166adc1d239956e4c4f, e7e03399361a4e5cb98f9a4cce1b4c95, 96b69879ee654b0ab8c13561a3eb1904, 19c182713b0c45da9006cf425c82decb, a25169b6ef75492c8a531f058df7e2ec.
- Highest client decode throughput in this experiment: Qwen/Qwen3-8B 4 bit, ctx-2048, median client decode 1.8438 tokens/s. Evidence run IDs: 50851668004947a5b97b916db4396b29, 3fa60369d2c34961ad8c0d43553b5009, 9171c3e95c38446f872192de71b99410, f25e49acca61492ab43ff4b2328e19ee, e61994f8b9b345b58f2babca1d0c0ae8, ce99b3f19f18425e9c69450d8f7d79c1, f8a41461723643ef9e5c49752436eb09, d88c41b43c4c40fca0299ccb8e753e6d, c15f9e8d9e7c492094fa804c72175823, 0845b2a50d2b4e5c9ae1dd59177e0725, 1005c8713c444d4cad063ec80406530f, 140d9b6c16cc44e084cff713ff4f7ba6, c72dc30c9970491baf926d9d4871566b, 936e6d4f9f60447eadbe7e4623d444c3, 5c223e89b0ca4e3891667f0cec168080, 63d419b134054b1bb0c8ce808359d7c8, a6a3e6522036403f82928c2cf97ba3c0, f5315a153823423f98d61075ce62ee18, 70e0c1c5f34e4da5b6548b2c540e4566, 34b25dd55e7a4bc3b64850e24978f188, 6dd60109c0bc4ef3b986af67da3a6f00, f8cb562a67874cea9057fe1b8ec0a9c3, 346c5f0337e94f5fa47b023b7f37fc5b, 56f0fb35a9b14936b3730d97f2295a7a, 5c1059f1d7a94b79841886a2389390e2, 1bea4cd5bdb9475d852a920000e09a04, f709c6e6bace4892a080828807633bde, 14c159c4270049e5834b11f9c5ec271f, 97279837da874776a5658ba7ea91017f, 222fd8b807d14461bceb18ca239f797e.

### quantisation-apple

- Best responsiveness in this experiment: Qwen/Qwen3-8B 8 bit, ctx-2048, median TTFT 561.6287 ms. Evidence run IDs: 62abb02eb9484adbb6142ec29662af00, bbb50af3d89d4278945f9e62e557b1f1, 3b2e4387a5bc4598826b323ae84f067c, 6dab8341c738410a8059930ed3017a43, c4b05383ba3d4568a723aaf9084f2c72, 08558c41060643d0a6717ec35cd45086, ff3dd3cac2514f869c5892083886d5a8, fc59b69bbc714f4ab9123eba3c586362, 67507da0cab7407e88213cd095a715e2, a2e935a6c5d841839cf09ce33c274c93.
- Best memory efficiency in this experiment: Qwen/Qwen3-8B 4 bit, ctx-2048, median peak backend memory 5609523248 bytes. Evidence run IDs: 6bb582a3a46c4c20926e5803520383fd, ba727acf46d64825bd72ee719320b74c, 72352a339c5f4dceb204728ea3d3c083, 14679a8aaff9420db1f70eafe36ba4c6, 7e3fb457b9604645ab0742b16588d13a, 132fdabca75c416ab0998db26576cfd7, a15faed15f734b7593eb4da426bd5c2d, 7e2d1dfe88114cc2a1fcf82f0fd08801, 847de874b2b94497acd41ba79315eec7, 4d1a350cc29942ae8d08942a16b1595e.
- Highest client decode throughput in this experiment: Qwen/Qwen3-8B 4 bit, ctx-2048, median client decode 100.6526 tokens/s. Evidence run IDs: 6bb582a3a46c4c20926e5803520383fd, ba727acf46d64825bd72ee719320b74c, 72352a339c5f4dceb204728ea3d3c083, 14679a8aaff9420db1f70eafe36ba4c6, 7e3fb457b9604645ab0742b16588d13a, 132fdabca75c416ab0998db26576cfd7, a15faed15f734b7593eb4da426bd5c2d, 7e2d1dfe88114cc2a1fcf82f0fd08801, 847de874b2b94497acd41ba79315eec7, 4d1a350cc29942ae8d08942a16b1595e.

### quantisation-apple-completion

- Best responsiveness in this experiment: Qwen/Qwen3-8B 4 bit, ctx-2048, median TTFT 556.9139 ms. Evidence run IDs: 9842c3a06af941d7bca975ff11553d40, 917fdae36b7f4d089e7af0d6c8a3dd41, 7647edb474eb4feab9253083f4184ccd, 8eb67945119d4d6da6ec5f11c170e90d, 1de520cc8d9a46c2abd664a195bd95cc, da1e59e0279c4888aa45b353d6551fca, 66f9a9204a9540089b05c3b6030d4766, 6bb3d21ada0a470ba620818770951c87, 0cc45bb24d7740f68ce6a5e0b9c3635c, 3f95fcc0f6e44a32b89e7c0d081ae2f2, d5a98339236f47539bf52a4e4463d60a, 8093d0c437b04be48d2409cc233e78a6, e71ae89f750f4d8a898881f73161eb30, 9af824ee57a84b4ea5dcf6ab04e70c1c, 836dfc0f582f40dab42425f3b7eaef53, 74341bb4b6974d449b491457c6cfe8e9, 8a425b2a02634b0cad025a7a2bd0b8bb, 095babe6e81f4440a09e7bb861188983, 1d5f1a6fd2b74d799ddecda40c53adf6, ce4e88a0a9074b0ab06dd9a13da891fb, f41fd2ee87f948619e3f8ac2751415ab, 35bc0e7bff4846e2a50be8f788291241, ef9ec4c719dc4d69a987cff21e9f0bd9, a2d17126159e48f9bc0243f659b04dc0, c33740903d4640db8f6838b8191d1b4d, 29b40f847c0541a9a08eeb981d49091d, 0c057a63ecf4405c8fbaae63dcf8f91e, cb5005f287a14649b4282ad59857eec2, e2c71f4cf77b406fa504e39d1161f523, 607a2882fd91403f94eef2bdef01ce18.
- Best memory efficiency in this experiment: Qwen/Qwen3-8B 4 bit, ctx-2048, median peak backend memory 5609523248 bytes. Evidence run IDs: 9842c3a06af941d7bca975ff11553d40, 917fdae36b7f4d089e7af0d6c8a3dd41, 7647edb474eb4feab9253083f4184ccd, 8eb67945119d4d6da6ec5f11c170e90d, 1de520cc8d9a46c2abd664a195bd95cc, da1e59e0279c4888aa45b353d6551fca, 66f9a9204a9540089b05c3b6030d4766, 6bb3d21ada0a470ba620818770951c87, 0cc45bb24d7740f68ce6a5e0b9c3635c, 3f95fcc0f6e44a32b89e7c0d081ae2f2, d5a98339236f47539bf52a4e4463d60a, 8093d0c437b04be48d2409cc233e78a6, e71ae89f750f4d8a898881f73161eb30, 9af824ee57a84b4ea5dcf6ab04e70c1c, 836dfc0f582f40dab42425f3b7eaef53, 74341bb4b6974d449b491457c6cfe8e9, 8a425b2a02634b0cad025a7a2bd0b8bb, 095babe6e81f4440a09e7bb861188983, 1d5f1a6fd2b74d799ddecda40c53adf6, ce4e88a0a9074b0ab06dd9a13da891fb, f41fd2ee87f948619e3f8ac2751415ab, 35bc0e7bff4846e2a50be8f788291241, ef9ec4c719dc4d69a987cff21e9f0bd9, a2d17126159e48f9bc0243f659b04dc0, c33740903d4640db8f6838b8191d1b4d, 29b40f847c0541a9a08eeb981d49091d, 0c057a63ecf4405c8fbaae63dcf8f91e, cb5005f287a14649b4282ad59857eec2, e2c71f4cf77b406fa504e39d1161f523, 607a2882fd91403f94eef2bdef01ce18.
- Highest client decode throughput in this experiment: Qwen/Qwen3-8B 4 bit, ctx-2048, median client decode 102.3403 tokens/s. Evidence run IDs: 9842c3a06af941d7bca975ff11553d40, 917fdae36b7f4d089e7af0d6c8a3dd41, 7647edb474eb4feab9253083f4184ccd, 8eb67945119d4d6da6ec5f11c170e90d, 1de520cc8d9a46c2abd664a195bd95cc, da1e59e0279c4888aa45b353d6551fca, 66f9a9204a9540089b05c3b6030d4766, 6bb3d21ada0a470ba620818770951c87, 0cc45bb24d7740f68ce6a5e0b9c3635c, 3f95fcc0f6e44a32b89e7c0d081ae2f2, d5a98339236f47539bf52a4e4463d60a, 8093d0c437b04be48d2409cc233e78a6, e71ae89f750f4d8a898881f73161eb30, 9af824ee57a84b4ea5dcf6ab04e70c1c, 836dfc0f582f40dab42425f3b7eaef53, 74341bb4b6974d449b491457c6cfe8e9, 8a425b2a02634b0cad025a7a2bd0b8bb, 095babe6e81f4440a09e7bb861188983, 1d5f1a6fd2b74d799ddecda40c53adf6, ce4e88a0a9074b0ab06dd9a13da891fb, f41fd2ee87f948619e3f8ac2751415ab, 35bc0e7bff4846e2a50be8f788291241, ef9ec4c719dc4d69a987cff21e9f0bd9, a2d17126159e48f9bc0243f659b04dc0, c33740903d4640db8f6838b8191d1b4d, 29b40f847c0541a9a08eeb981d49091d, 0c057a63ecf4405c8fbaae63dcf8f91e, cb5005f287a14649b4282ad59857eec2, e2c71f4cf77b406fa504e39d1161f523, 607a2882fd91403f94eef2bdef01ce18.

### quantisation-cuda-8gb

- Best responsiveness in this experiment: Qwen/Qwen3-8B 4 bit, ctx-2048, median TTFT 2788.9667 ms. Evidence run IDs: 52b0cf02de424d2caaf6ea012a58a978, c7ba4fc767854c1aa733cd3f471a5939, 024ab9060af54a0182f22cc04b37b59b, 332346e8799744b796b8331c0ce19178, 761482ca6030421cbf00164259df59d9, cadc043f16674582a582b9cdd2849427, 35a21db854544ecf8b45a8012e07c6e2, cd74c00e8373439fa83671d7e775f312, 59682682d79d47c0b48f975305b3923c, d936930697c640dcb37c558cf1fd753e, bc363f3e47f34a7690f2b7ed38e69f5d, 924812055f01423aaa7ccd3ee9bd0f12, 2f91898470ad41dca8a44379c5e51788, 3607e59a532a428b9fcca6001ad236ae, a707c170345241a097654491d3e14a48, 7f6f103fdd7143d4a3630d689697f427, 12b2cbf346514648a0731da830164784, 44f43b00f94542679fca1d734fa5326d, 5b0de324911a4aafab1ac67a237f2d76, 1b6274c54d754ab796610a730919b897, d6eb6571db8646d9aec5004d3a30c6c2, 93e1bea50f06479197f3849881e2fae9, 8e9aaa3836db4ae09454acd7b74afeab, 80ed8c57f0e24045aa2cf32f6447e79d, 118fe2bfe6e54640ac52f907765082bc, edb1c7bd55b9425e86c60cb3092c52b7, 2bae16e2b6eb4633bfcaf9ec98b23172, 587ce30ee4084511a641b1557db061a1, 454c00b0764249c1b646c0c48399e9be, 43dbeb7eed0b4879baac30a50cbb6d12.
- Best memory efficiency in this experiment: Qwen/Qwen3-8B 4 bit, ctx-2048, median peak backend memory 7841686528 bytes. Evidence run IDs: 52b0cf02de424d2caaf6ea012a58a978, c7ba4fc767854c1aa733cd3f471a5939, 024ab9060af54a0182f22cc04b37b59b, 332346e8799744b796b8331c0ce19178, 761482ca6030421cbf00164259df59d9, cadc043f16674582a582b9cdd2849427, 35a21db854544ecf8b45a8012e07c6e2, cd74c00e8373439fa83671d7e775f312, 59682682d79d47c0b48f975305b3923c, d936930697c640dcb37c558cf1fd753e, bc363f3e47f34a7690f2b7ed38e69f5d, 924812055f01423aaa7ccd3ee9bd0f12, 2f91898470ad41dca8a44379c5e51788, 3607e59a532a428b9fcca6001ad236ae, a707c170345241a097654491d3e14a48, 7f6f103fdd7143d4a3630d689697f427, 12b2cbf346514648a0731da830164784, 44f43b00f94542679fca1d734fa5326d, 5b0de324911a4aafab1ac67a237f2d76, 1b6274c54d754ab796610a730919b897, d6eb6571db8646d9aec5004d3a30c6c2, 93e1bea50f06479197f3849881e2fae9, 8e9aaa3836db4ae09454acd7b74afeab, 80ed8c57f0e24045aa2cf32f6447e79d, 118fe2bfe6e54640ac52f907765082bc, edb1c7bd55b9425e86c60cb3092c52b7, 2bae16e2b6eb4633bfcaf9ec98b23172, 587ce30ee4084511a641b1557db061a1, 454c00b0764249c1b646c0c48399e9be, 43dbeb7eed0b4879baac30a50cbb6d12.
- Highest client decode throughput in this experiment: Qwen/Qwen3-8B 4 bit, ctx-2048, median client decode 12.2357 tokens/s. Evidence run IDs: 52b0cf02de424d2caaf6ea012a58a978, c7ba4fc767854c1aa733cd3f471a5939, 024ab9060af54a0182f22cc04b37b59b, 332346e8799744b796b8331c0ce19178, 761482ca6030421cbf00164259df59d9, cadc043f16674582a582b9cdd2849427, 35a21db854544ecf8b45a8012e07c6e2, cd74c00e8373439fa83671d7e775f312, 59682682d79d47c0b48f975305b3923c, d936930697c640dcb37c558cf1fd753e, bc363f3e47f34a7690f2b7ed38e69f5d, 924812055f01423aaa7ccd3ee9bd0f12, 2f91898470ad41dca8a44379c5e51788, 3607e59a532a428b9fcca6001ad236ae, a707c170345241a097654491d3e14a48, 7f6f103fdd7143d4a3630d689697f427, 12b2cbf346514648a0731da830164784, 44f43b00f94542679fca1d734fa5326d, 5b0de324911a4aafab1ac67a237f2d76, 1b6274c54d754ab796610a730919b897, d6eb6571db8646d9aec5004d3a30c6c2, 93e1bea50f06479197f3849881e2fae9, 8e9aaa3836db4ae09454acd7b74afeab, 80ed8c57f0e24045aa2cf32f6447e79d, 118fe2bfe6e54640ac52f907765082bc, edb1c7bd55b9425e86c60cb3092c52b7, 2bae16e2b6eb4633bfcaf9ec98b23172, 587ce30ee4084511a641b1557db061a1, 454c00b0764249c1b646c0c48399e9be, 43dbeb7eed0b4879baac30a50cbb6d12.

- These recommendations apply only to the measured host, runtime and workload. They are not a universal hardware ranking. Smoke runs are excluded because they use a smaller model and a shorter output cap.

## Figures

### quantisation decode mlx

![quantisation_decode_mlx](figures/quantisation_decode_mlx.png)

### quantisation memory mlx

![quantisation_memory_mlx](figures/quantisation_memory_mlx.png)

### quantisation decode transformers

![quantisation_decode_transformers](figures/quantisation_decode_transformers.png)

### quantisation memory transformers

![quantisation_memory_transformers](figures/quantisation_memory_transformers.png)

### context ttft mlx

![context_ttft_mlx](figures/context_ttft_mlx.png)

### context e2e mlx

![context_e2e_mlx](figures/context_e2e_mlx.png)

### context ttft transformers

![context_ttft_transformers](figures/context_ttft_transformers.png)

### context e2e transformers

![context_e2e_transformers](figures/context_e2e_transformers.png)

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
