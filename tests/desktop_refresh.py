"""How often Windows refreshes the desktop. Visible-window timings mean nothing below about 50 a second (screen asleep).

    py -3 desktop_refresh.py [seconds to keep the display on]
"""
import ctypes
import sys
import time

hold = float(sys.argv[1]) if len(sys.argv) > 1 else 0
if hold:  # ES_CONTINUOUS | ES_DISPLAY_REQUIRED | ES_SYSTEM_REQUIRED: ends with this program
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000003)
    time.sleep(3)
start = time.perf_counter()
for _ in range(20):
    ctypes.windll.dwmapi.DwmFlush()
print(f'desktop refresh: {20 / (time.perf_counter() - start):.1f} per second', flush=True)
time.sleep(hold)
