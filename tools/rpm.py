# 에뮬레이터 프로세스 메모리에서 PS1 RAM을 직접 읽고 쓴다(정지 없이)
import ctypes,struct
from ctypes import wintypes
k=ctypes.WinDLL('kernel32',use_last_error=True)
k.OpenProcess.restype=wintypes.HANDLE; k.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD]
k.ReadProcessMemory.argtypes=[wintypes.HANDLE,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t)]
k.WriteProcessMemory.argtypes=k.ReadProcessMemory.argtypes
class MBI(ctypes.Structure): _fields_=[('b',ctypes.c_uint64),('ab',ctypes.c_uint64),('ap',ctypes.c_uint32),('pi',ctypes.c_uint32),('rs',ctypes.c_uint64),('st',ctypes.c_uint32),('pr',ctypes.c_uint32),('ty',ctypes.c_uint32),('p2',ctypes.c_uint32)]
k.VirtualQueryEx.argtypes=[wintypes.HANDLE,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t]; k.VirtualQueryEx.restype=ctypes.c_size_t
class Ram:
    def __init__(s,pid): s.h=k.OpenProcess(0x438,False,pid); s.b=None; assert s.h
    def raw(s,a,n):
        b=ctypes.create_string_buffer(n); g=ctypes.c_size_t()
        return b.raw if k.ReadProcessMemory(s.h,a,b,n,ctypes.byref(g)) and g.value==n else None
    def find(s):
        """커널 RAM 표식(0x80010000 이후 게임 코드) 대신 크기로 후보를 찾아 예외벡터로 확인"""
        a=0;m=MBI();C=[]
        while k.VirtualQueryEx(s.h,a,ctypes.byref(m),ctypes.sizeof(m)):
            if m.st==0x1000 and m.rs in(0x200000,0x800000,0x1000000) and m.pr in(4,0x40) and m.ty==0x40000: C.append((m.b,m.rs))
            a=m.b+m.rs
        for b,n in C:
            for o in (0,):
                v=s.raw(b+o+0x80,16)
                if v and v[:4]==bytes.fromhex('00001a3c') and v[8:12]==bytes.fromhex('08004003'): s.b=b+o; return s.b
        return None
    def read(s,a,n):
        if s.b is None and s.find() is None: raise IOError('RAM 위치를 못 찾음')
        return s.raw(s.b+(a&0x1fffff),n)
    def write(s,a,d):
        if s.b is None: s.find()
        g=ctypes.c_size_t(); assert k.WriteProcessMemory(s.h,s.b+(a&0x1fffff),bytes(d),len(d),ctypes.byref(g))
