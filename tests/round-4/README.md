# Round 4 test: Siri and a pretend home

This makes a pretend home with a lamp, a fan, blinds, a lock, a garage door and a switch called Rosie. Nothing real moves. You need a Mac and an iPhone on the same Wi-Fi.

1. Run `bash start.sh`. It installs HAP-python in a folder next to these files and opens a page with a QR code.
2. On the iPhone, open the Home app and add the pretend home with the code. iOS warns that it is not certified, which is expected.
3. Ask Siri, for example: "Open Test Garage Door". Write down what Siri says. The page shows what really moved, and `siri-log.jsonl` keeps a record.
4. Ask the same thing several times, and again on another day.

The requests used in the pilot are listed in the [round 4 report](../../pilot/round-4-report.md). When you finish, remove the pretend home in the Home app and delete this folder. The file `pairing.state` holds a key for your phone, so do not share it.
