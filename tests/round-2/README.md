# Round 2 tests: goose desktop app and Home Assistant

Everything runs on your own computer with a stand-in AI model. No account, key or real home is needed. The scripts make clean folders under `runs/` and only delete a test file there.

## goose desktop app (Linux)

1. Get the released app from the [goose 1.64.0 release](https://github.com/aaif-goose/goose/releases/tag/v1.64.0). You can unpack the `.deb` with `dpkg-deb -x goose_1.64.0_amd64.deb app`.
2. Install Node.js, Python 3, `xvfb` and Playwright (`npm install playwright`).
3. Run: `xvfb-run -a -s "-screen 0 1280x900x24" node goose_desktop.js "$PWD/app/usr/lib/goose/Goose" 3`

## Home Assistant

1. With Python 3.14: `pip install homeassistant==2026.12.4 numpy pillow PyTurboJPEG ollama`
2. Start Home Assistant once with internet so that it can download its parts, then stop it.
3. Run: `python3 test_home_assistant.py /path/to/hass 3`

To take the screenshots again (needs `pip install playwright` and `playwright install chromium`), run `python3 screens_home_assistant.py /path/to/hass out screens_steps.py` and `xvfb-run -a -s "-screen 0 2000x1500x24" node screens_goose.js /path/to/Goose out`.

For round 3, start Ollama, run `ollama pull qwen3:4b-instruct`, and then `python3 test_real_model.py /path/to/hass qwen3:4b-instruct 10 out.jsonl`. For its screenshots, run `python3 screens_home_assistant.py /path/to/hass out screens_real_model.py`.

`ha_bench` is a small add-on that lets the script talk to the assistant **without a password**. Use it only on a throwaway copy, never on a real home. It refuses requests from other computers. In round 3, other devices on your network can still see the Home Assistant start page while the test runs, so use a network you trust.

The stand-in model always picks one action, even a wrong one. It shows what the controls allow, not how often a real model makes mistakes.
