"""Runs a program on its own invisible Windows desktop: no window, taskbar button or focus change.

    python tests/run_hidden.py <timeout seconds> <program> [arguments...]

It runs at idle priority. For a speed measurement on a quiet PC, set KEEP_PRIORITY=1.
Whatever ends with a crash or is stopped from outside leaves a line with its real code in silent_ends.txt in the temporary folder.
"""
import ctypes
import os
import subprocess
import sys
import tempfile
import time
from ctypes import wintypes

DESKTOP = "GrimGardenTests"
GENERIC_ALL = 0x10000000
CREATE_NO_WINDOW = 0x08000000


class StartupInfo(ctypes.Structure):
    _fields_ = [("cb", wintypes.DWORD), ("reserved", wintypes.LPWSTR), ("desktop", wintypes.LPWSTR),
                ("title", wintypes.LPWSTR)] + [(f"n{i}", wintypes.DWORD) for i in range(8)] + [
                ("show", wintypes.WORD), ("reserved2_size", wintypes.WORD), ("reserved2", ctypes.c_void_p),
                ("stdin", wintypes.HANDLE), ("stdout", wintypes.HANDLE), ("stderr", wintypes.HANDLE)]


class ProcessInfo(ctypes.Structure):
    _fields_ = [("process", wintypes.HANDLE), ("thread", wintypes.HANDLE),
                ("pid", wintypes.DWORD), ("tid", wintypes.DWORD)]


def main() -> int:
    timeout, command = float(sys.argv[1]), sys.argv[2:]
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    user32.CreateDesktopW.restype = wintypes.HANDLE
    user32.CreateDesktopW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR, ctypes.c_void_p,
                                      wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p]
    user32.CloseDesktop.argtypes = [wintypes.HANDLE]
    kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel32.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel32.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel32.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]

    desktop = user32.CreateDesktopW(DESKTOP, None, None, 0, GENERIC_ALL, None)
    if not desktop:
        raise ctypes.WinError(ctypes.get_last_error())
    startup, info = StartupInfo(), ProcessInfo()
    startup.cb, startup.desktop = ctypes.sizeof(startup), DESKTOP
    line = ctypes.create_unicode_buffer(subprocess.list2cmdline(command))
    if not kernel32.CreateProcessW(None, line, None, None, False, CREATE_NO_WINDOW | subprocess.IDLE_PRIORITY_CLASS, None, None,
                                   ctypes.byref(startup), ctypes.byref(info)):
        raise ctypes.WinError(ctypes.get_last_error())
    end = time.monotonic() + timeout
    while kernel32.WaitForSingleObject(info.process, 1000) != 0:
        if time.monotonic() > end:
            kernel32.TerminateProcess(info.process, 1)
            print("timed out and was stopped")
            break
        if not os.environ.get("KEEP_PRIORITY"):  # Godot raises itself above normal when its window opens
            kernel32.SetPriorityClass(info.process, subprocess.IDLE_PRIORITY_CLASS)
    code = wintypes.DWORD()
    kernel32.GetExitCodeProcess(info.process, ctypes.byref(code))
    for handle in (info.thread, info.process):
        kernel32.CloseHandle(handle)
    user32.CloseDesktop(desktop)
    if code.value > 255:  # a shell shows 127 for all of these: a crash and a stop from outside look the same there
        word = f"{time.strftime('%Y-%m-%d %H:%M:%S')} ended with 0x{code.value:08X}: {subprocess.list2cmdline(command)}"
        print(word)
        with open(os.path.join(tempfile.gettempdir(), "silent_ends.txt"), "a", encoding="utf-8") as file:
            file.write(word + "\n")
    return code.value


sys.exit(main())
