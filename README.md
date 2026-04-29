# RAMForge

Windows RAM and process monitor with AI anomaly detection. Built because Task Manager doesn't tell you why something spiked.

**Status:** Active. 32 tests passing.

---

## What it does

- Real-time RAM usage monitoring by process
- AI anomaly detection via Claude: flags unusual memory growth patterns and suggests likely causes
- Desktop GUI (customtkinter) — no browser required
- Process kill and priority adjustment from the interface
- Alert thresholds configurable per process or globally

## Stack

Python, customtkinter, psutil, Anthropic SDK, pytest

## Running locally

```bash
pip install -e .
python main.py
# requires Windows; auto-elevates for process management features
```

## Tests

```bash
pytest -v
```

## License

MIT

## Contact

turleyalex0@gmail.com
