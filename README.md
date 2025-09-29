# Concurrent TCP Port Scanner

A simple, safe TCP *connect-style* port scanner written in Python. It performs concurrent TCP connection attempts to a range of ports and reports which ports are open. This tool is designed for speed, safety, and ease-of-use — and **must only be used on systems you own or have explicit permission to scan**.

---

## Features

- TCP **connect** scan (no raw packets, no SYN spoofing).
- Concurrent scanning using `concurrent.futures.ThreadPoolExecutor` for fast results.
- Socket timeouts and resource-safe socket closing.
- Optional small rate limiting (delay between attempts) to reduce network load.
- Save results to an output file (one line per discovered open port).
- CLI with flexible options (`start`, `end`, `timeout`, `workers`, `delay`, `out`, `show-closed`).

---

## Quick Start

1. Clone the repository or download zip code.
```bash
git clone https://github.com/Sammy750-cyber/port-scanner
cd port-scanner
```

2. Run from the command line:

```bash
python3 portscanner.py google.com --start 1 --end 1024 --workers 200 --timeout 0.8 --out myscan.txt
```
### Screenshot
An example scan on google.com

   ![Alt text](screenshots/scan.png)

If you prefer to use it from a Python program, import the `PortScanner` class and call its methods, works pretty much the same way:

```py
from portscanner import PortScanner

scanner = PortScanner("192.0.2.1", start=1, end=200, workers=50, timeout=0.5)
scanner.resolve()     # resolves hostname to IP
opened = scanner.scan()
scanner.save("results.txt")
```

---

## Command-line options

```
usage: portscanner.py [-h] [--start START] [--end END]
                      [--timeout TIMEOUT] [--workers WORKERS]
                      [--delay DELAY] [--out OUT] [--show-closed]
                      target

positional arguments:
  target                hostname or IP to scan

optional arguments:
  -h, --help            show this help message and exit
  --start START         start port (inclusive). default: 0
  --end END             end port (inclusive). default: 100
  --timeout TIMEOUT     socket timeout in seconds. default: 1.0
  --workers WORKERS     concurrent worker threads. default: 100
  --delay DELAY         delay (seconds) after each connect. default: 0.0
  --out OUT             output file name (append). default: scan.txt
  --show-closed         print closed ports too (verbose)
```

---

## Implementation Notes

- The scanner uses `socket.connect_ex()` for each port. A return code of `0` means the connection succeeded and the port is likely open.
- Sockets are explicitly closed in a `finally` block to avoid leaking file descriptors.
- A `timeout` is set on sockets to avoid long blocking when a port is filtered or the host is slow to respond.
- Concurrency is achieved with a `ThreadPoolExecutor`; the `workers` parameter controls parallelism.
- The scanner normalizes port range inputs and swaps start/end automatically if they are reversed.

---

## Ethical & Legal Notice

**Only** scan systems you own or have explicit written permission to scan. Port scanning can be considered a hostile action by network owners, ISPs, or hosting providers — and may violate local laws or terms of service. Use this tool responsibly.

---

## Extensions & Next Steps (Ideas)

If you'd like to extend this tool, consider:

- Adding CSV/JSON output formats.
- Service detection (`in progress`)
- Adding a progress indicator or simple progress bar for large scans.
- Implementing chunked scanning so results persist during long scans.
- Adding reverse DNS lookups for discovered hosts.
- Adding logging with log levels (`DEBUG`, `INFO`, `ERROR`) instead of `print()`.
- Implementing an `asyncio`-based version for environments where threads are less desirable.
- Adding unit tests for `PortScanner` methods.
- Building a lightweight GUI or web interface for non-CLI users.

Feel free to improve this tool and include any additional features you want and is not listed above and commit changes
```bash
git add . 
git commit -M "commit message"
git push -u origin main
```

---

## Example

Command-line example scanning ports 1–1024 on `192.168.0.1`, my home network:

```bash
python3 portscanner.py 192.168.0.1 --start 1 --end 1024 --workers 200 --timeout 0.6 --out example_scan.txt
```
Result:
![Alt text](screenshots/scan2.png)

Programmatic example:

Copy and paste this code to the same directory as the port scanner for easy implementation save as `test.py`.
Your IP address may be differet from mine though, make sure to change that. If you're not sure of what your ip address is, in your linux machine type `ifconfig` and check your active interface.

```py
from portscanner import PortScanner

s = PortScanner("192.168.0.1", start=1, end=1024, workers=150, timeout=0.8)
print("Resolved IP:", s.resolve())
open_ports = s.scan()
if open_ports:
    s.save("example_scan.txt")
    print("Open ports:", open_ports)
else:
    print("No open ports found.")
```
![alt text](screenshots/test_file.png)

Result:

![alt text](screenshots/test_scan_result.png)

---


## Credits

If you enjoyed using this tools, Please give a star and  follow for more.

---

## Disclaimer
Please use this tool responsibly, scan only network ypou are authorized to scan. I will not be held responsible for any harm or damage caused by this tool.