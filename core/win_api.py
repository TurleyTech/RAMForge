import ctypes
from ctypes import wintypes

PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_SET_QUOTA = 0x0100
SE_DEBUG_NAME = "SeDebugPrivilege"
TOKEN_ADJUST_PRIVILEGES = 0x0020
TOKEN_QUERY = 0x0008
SE_PRIVILEGE_ENABLED = 0x00000002
SystemMemoryListInformation = 80
MemoryPurgeStandbyList = 4
MemoryEmptyWorkingSets = 2
MemoryFlushModifiedList = 3

class MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ('dwLength', wintypes.DWORD),
        ('dwMemoryLoad', wintypes.DWORD),
        ('ullTotalPhys', ctypes.c_ulonglong),
        ('ullAvailPhys', ctypes.c_ulonglong),
        ('ullTotalPageFile', ctypes.c_ulonglong),
        ('ullAvailPageFile', ctypes.c_ulonglong),
        ('ullTotalVirtual', ctypes.c_ulonglong),
        ('ullAvailVirtual', ctypes.c_ulonglong),
        ('ullAvailExtendedVirtual', ctypes.c_ulonglong),
    ]

class TOKEN_PRIVILEGES(ctypes.Structure):
    _fields_ = [
        ('PrivilegeCount', wintypes.DWORD),
        ('Luid', wintypes.LARGE_INTEGER),
        ('Attributes', wintypes.DWORD),
    ]

kernel32 = ctypes.windll.kernel32
psapi = ctypes.windll.psapi
ntdll = ctypes.windll.ntdll
advapi32 = ctypes.windll.advapi32

def enable_se_debug_privilege():
    hToken = wintypes.HANDLE()
    advapi32.OpenProcessToken(
        kernel32.GetCurrentProcess(),
        TOKEN_ADJUST_PRIVILEGES | TOKEN_QUERY,
        ctypes.byref(hToken)
    )
    luid = wintypes.LARGE_INTEGER()
    advapi32.LookupPrivilegeValueW(None, SE_DEBUG_NAME, ctypes.byref(luid))
    tp = TOKEN_PRIVILEGES()
    tp.PrivilegeCount = 1
    tp.Luid = luid
    tp.Attributes = SE_PRIVILEGE_ENABLED
    advapi32.AdjustTokenPrivileges(hToken, False, ctypes.byref(tp), 0, None, None)
    kernel32.CloseHandle(hToken)

def purge_standby_list():
    command = ctypes.c_int(MemoryPurgeStandbyList)
    ntdll.NtSetSystemInformation(SystemMemoryListInformation, ctypes.byref(command), ctypes.sizeof(command))

def empty_working_sets_system():
    command = ctypes.c_int(MemoryEmptyWorkingSets)
    ntdll.NtSetSystemInformation(SystemMemoryListInformation, ctypes.byref(command), ctypes.sizeof(command))

def empty_process_working_set(pid: int) -> bool:
    handle = kernel32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_SET_QUOTA, False, pid)
    if not handle:
        return False
    result = psapi.EmptyWorkingSet(handle)
    kernel32.CloseHandle(handle)
    return bool(result)

def get_global_memory_status() -> dict:
    stat = MEMORYSTATUSEX()
    stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
    return {
        'percent_used': stat.dwMemoryLoad,
        'total_phys': stat.ullTotalPhys,
        'avail_phys': stat.ullAvailPhys,
        'total_pagefile': stat.ullTotalPageFile,
        'avail_pagefile': stat.ullAvailPageFile,
    }
