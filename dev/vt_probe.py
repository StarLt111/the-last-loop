"""Does a fresh Windows console understand ANSI colour?

Allocates a console, runs swipl writing raw ESC sequences to CONOUT$, then dumps the
screen buffer.  'X' in a red attribute means the console parsed the escape; literal
characters mean it does not do VT.
"""
import ctypes
import ctypes.wintypes as wt
import subprocess
import sys

k32 = ctypes.windll.kernel32
k32.AllocConsole()

GENERIC_READ, GENERIC_WRITE = 0x80000000, 0x40000000


class COORD(ctypes.Structure):
    _fields_ = [('X', wt.SHORT), ('Y', wt.SHORT)]


class SMALL_RECT(ctypes.Structure):
    _fields_ = [('Left', wt.SHORT), ('Top', wt.SHORT),
                ('Right', wt.SHORT), ('Bottom', wt.SHORT)]


class CONSOLE_SCREEN_BUFFER_INFO(ctypes.Structure):
    _fields_ = [('dwSize', COORD), ('dwCursorPosition', COORD),
                ('wAttributes', wt.WORD), ('srWindow', SMALL_RECT),
                ('dwMaximumWindowSize', COORD)]


k32.GetConsoleScreenBufferInfo.argtypes = [wt.HANDLE,
                                           ctypes.POINTER(CONSOLE_SCREEN_BUFFER_INFO)]
k32.GetConsoleScreenBufferInfo.restype = wt.BOOL
k32.ReadConsoleOutputCharacterW.argtypes = [wt.HANDLE, wt.LPWSTR, wt.DWORD, COORD,
                                            ctypes.POINTER(wt.DWORD)]
k32.ReadConsoleOutputCharacterW.restype = wt.BOOL
k32.ReadConsoleOutputAttribute.argtypes = [wt.HANDLE, ctypes.POINTER(wt.WORD), wt.DWORD,
                                           COORD, ctypes.POINTER(wt.DWORD)]
k32.ReadConsoleOutputAttribute.restype = wt.BOOL
k32.CreateFileW.restype = wt.HANDLE
k32.CreateFileW.argtypes = [wt.LPCWSTR, wt.DWORD, wt.DWORD, wt.LPVOID, wt.DWORD,
                            wt.DWORD, wt.HANDLE]

hout = k32.CreateFileW('CONOUT$', GENERIC_READ | GENERIC_WRITE, 3, None, 3, 0, None)

GOAL = 'format("~c[1;31mX~c[0m~n",[27,27]),halt'

with open('CONOUT$', 'w') as con:
    subprocess.run([sys.argv[1], '-q', '-g', GOAL], stdout=con, check=True)

info = CONSOLE_SCREEN_BUFFER_INFO()
k32.GetConsoleScreenBufferInfo(hout, ctypes.byref(info))
print('buffer %dx%d, cursor at (%d,%d)'
      % (info.dwSize.X, info.dwSize.Y, info.dwCursorPosition.X, info.dwCursorPosition.Y))

for row in range(0, min(info.dwCursorPosition.Y + 1, 6)):
    buf = ctypes.create_unicode_buffer(info.dwSize.X + 1)
    read = wt.DWORD(0)
    k32.ReadConsoleOutputCharacterW(hout, buf, info.dwSize.X, COORD(0, row),
                                    ctypes.byref(read))
    attrs = (wt.WORD * info.dwSize.X)()
    n = wt.DWORD(0)
    k32.ReadConsoleOutputAttribute(hout, attrs, info.dwSize.X, COORD(0, row),
                                   ctypes.byref(n))
    text = buf.value[:read.value].rstrip()
    if text:
        print('row %d: %r  first attr 0x%04x' % (row, text, attrs[0]))
