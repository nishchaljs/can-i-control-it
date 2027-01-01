# Raw results

| File | Computer | Product | Date (UTC) |
|---|---|---|---|
| `cloud-linux-x86_64_goose-1.65.0-dev.txt` | Cloud computer, Linux, Intel/AMD type | goose 1.65.0, built from commit `9bbd813` | January 1, 2027 |
| `laptop-linux-arm64_goose-1.64.0.txt` | MacBook Air, in a Linux virtual machine | goose 1.64.0, official release | January 1, 2027 |
| `cloud-linux-x86_64_reachy-mini-1.17.0.dev0.txt` | Cloud computer, Linux, Intel/AMD type | Reachy Mini software, commit `fe14837`, simulation | January 1, 2027 |
| `laptop-linux-arm64_reachy-mini-1.17.0.dev0.txt` | MacBook Air, in a Linux virtual machine | Reachy Mini software, commit `fe14837`, simulation | January 1, 2027 |
| `round-2_goose-desktop-1.64.0.jsonl` | Cloud computer, Linux, Intel/AMD type | goose desktop app 1.64.0, official release | January 1, 2027 |
| `round-2_home-assistant-2026.12.4.jsonl` | Cloud computer, Linux, Intel/AMD type | Home Assistant 2026.12.4, simulated devices | January 1, 2027 |
| `round-3_home-assistant-real-model-qwen3-4b.jsonl` | Cloud computer, Linux, Intel/AMD type | Home Assistant 2026.12.4 with `qwen3:4b-instruct` in Ollama 0.40.26 | January 1, 2027 |
| `round-4_siri.jsonl` | iPhone, through a MacBook Air | Siri (AI beta) on an iPhone 18 Pro, iOS 27.3.1, with a pretend home made with HAP-python 6.0.3 | January 1, 2027 |

The Siri file shows only what the devices were told to do, in local time (Pacific). What Siri said is in the [report](../pilot/round-4-report.md) and its screenshots. In the round 2 script runs nobody was signed in, so the record named the AI. In the web page it named the signed-in person, as the [screenshots](../pilot/screenshots.md) show.

The laptop runs used Linux inside the laptop, not macOS itself. In the cloud robot file, runs 2 and 3 show only the stop test.

Checksum of the goose 1.64.0 download used on the laptop (`goose-aarch64-unknown-linux-gnu.tar.bz2`, SHA-256):
`0249f932e4018d6989e6ab5333c4fbfc6c886e1e2fffe9f250610008737da0f2`

Checksum of the goose desktop download (`goose_1.64.0_amd64.deb`, SHA-256):
`86285501db3f937097ed4b2342b6d40ac325ec9701e6ddbd702e6998bf998254`

How to read the numbers: see [how to run the tests](../tests/README.md).
