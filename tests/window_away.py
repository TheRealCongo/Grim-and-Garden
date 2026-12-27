"""window_away.py <window handle>: tells that one window that somebody has clicked elsewhere, and a second later that he is back."""
import ctypes, sys, time
post = ctypes.WinDLL("user32").PostMessageW
post.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t]
window = int(sys.argv[1])
for message, word in [(0x0086, 0), (0x0006, 0), (0x001C, 0), (0x0008, 0)]:
    post(window, message, word, 0)
time.sleep(0.3)
for message, word in [(0x001C, 1), (0x0086, 1), (0x0006, 1), (0x0007, 0)]:
    post(window, message, word, 0)
