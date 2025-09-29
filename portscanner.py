#!/usr/bin/env python3
"""
    CURRENT FEATURES
Port scanner (safe, TCP connect style)
- Concurrent
- Socket timeouts & resource-safe
- Small rate limiting option
- Output to file (append)
Use only on hosts you own or have permission to scan.
"""

import socket
import argparse
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Tuple

class PortScanner:
    def __init__(self, host: str, start: int = 0, end: int = 100,
                 timeout: float = 1.0, workers: int = 100, delay: float = 0.0,
                 show_closed: bool = False):
        self.host = host
        self.timeout = timeout
        self.workers = max(1, workers)
        self.delay = max(0.0, delay)
        self.show_closed = show_closed

        # normalize range
        if start < 0:
            start = 0
        if end < 0:
            end = 0
        if start > end:
            start, end = end, start

        self.start = start
        self.end = end
        self.open_ports: List[int] = []
        self.ip = None

    def resolve(self) -> str:
        """Resolve hostname to IP (raises socket.gaierror on failure)."""
        self.ip = socket.gethostbyname(self.host)
        return self.ip

    def _scan_port(self, port: int) -> Tuple[int, bool, str]:
        """
        Attempt a TCP connect to (self.ip, port).
        Returns tuple (port, is_open, message)
        """
        s = None
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(self.timeout)
            # connect_ex returns 0 on success
            code = s.connect_ex((self.ip, port))
            if code == 0:
                return (port, True, f"{self.ip} port {port} is OPEN")
            else:
                return (port, False, f"{self.ip} port {port} is closed")
        except Exception as e:
            return (port, False, f"{self.ip} port {port} error: {e}")
        finally:
            if s:
                try:
                    s.close()
                except Exception:
                    pass
            if self.delay:
                time.sleep(self.delay)

    def scan(self) -> List[int]:
        """Scan the configured port range and populate self.open_ports."""
        if self.ip is None:
            self.resolve()

        ports = range(self.start, self.end + 1)
        # Use a thread pool to speed things up
        with ThreadPoolExecutor(max_workers=self.workers) as ex:
            futures = {ex.submit(self._scan_port, p): p for p in ports}
            for fut in as_completed(futures):
                try:
                    port, is_open, msg = fut.result()
                except Exception as e:
                    # Shouldn't happen because _scan_port catches exceptions,
                    # but include defensive handling
                    print(f"Unexpected error scanning port {futures[fut]}: {e}")
                    continue

                if is_open:
                    print(msg)
                    self.open_ports.append(port)
                else:
                    if self.show_closed:
                        print(msg)
        return self.open_ports

    def save(self, filename: str = "scan.txt", mode: str = "a"):
        """Save discovered open ports to a file, one per line (appends by default)."""
        if not filename.strip():
            filename = "scan.txt"
        with open(filename, mode) as fh:
            for p in self.open_ports:
                fh.write(f"{self.ip} port {p} is opened\n")

def parse_args():
    p = argparse.ArgumentParser(description="Simple concurrent TCP port scanner")
    p.add_argument("target", help="hostname or IP to scan")
    p.add_argument("--start", type=int, default=0, help="start port (inclusive)")
    p.add_argument("--end", type=int, default=100, help="end port (inclusive)")
    p.add_argument("--timeout", type=float, default=1.0, help="socket timeout in seconds")
    p.add_argument("--workers", type=int, default=100, help="concurrent workers")
    p.add_argument("--delay", type=float, default=0.0, help="delay (seconds) after each connect")
    p.add_argument("--out", default="scan.txt", help="output file name (append)")
    p.add_argument("--show-closed", action="store_true", help="print closed ports too")
    return p.parse_args()

if __name__ == "__main__":
    args = parse_args()

    # Basic validation
    if args.start < 0 or args.end < 0:
        print("Start and end ports must be non-negative integers.")
        sys.exit(1)
    if args.start > args.end:
        print("Start port greater than end port — swapping automatically.")
    
    scanner = PortScanner(
        host=args.target,
        start=args.start,
        end=args.end,
        timeout=args.timeout,
        workers=args.workers,
        delay=args.delay,
        show_closed=args.show_closed
    )

    try:
        ip = scanner.resolve()
    except socket.gaierror:
        print("Error resolving IP address for target:", args.target)
        sys.exit(1)

    print(f"Scanning {args.target} ({ip}) ports {scanner.start}..{scanner.end}")
    opened = scanner.scan()
    if opened:
        print("OPENED PORTS:", opened)
        scanner.save(args.out)
        print(f"Saved results to {args.out}")
    else:
        print("No opened ports found in range.")


"""
Other features to include,

- reading targets from a file 
using  a target file, probably -M for 
- service detection
- improve outputs  result based on the targets scanned

"""