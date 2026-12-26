import os, serial, time

PORT = 'COM6'
BACKUP_DIR = 'firmware_backup'
os.makedirs(BACKUP_DIR, exist_ok=True)

s = serial.Serial(PORT, 115200, timeout=0.3)
s.dtr = False
s.rts = False
time.sleep(0.2)

# 中断当前 boot.py 死循环并进入 Raw REPL
for _ in range(15):
    s.write(b'\x03')
    time.sleep(0.1)
s.read_all()
s.write(b'\r\x01')
time.sleep(0.2)
s.read_all()

def raw_exec(code, timeout=8.0):
    s.write(code.encode('utf-8') + b'\x04')
    buf = b''
    deadline = time.time() + timeout
    while time.time() < deadline:
        chunk = s.read(4096)
        if chunk:
            buf += chunk
            if buf.count(b'\x04') >= 2:
                break
        else:
            time.sleep(0.05)
    text = buf.decode('utf-8', 'ignore')
    if text.startswith('OK'):
        text = text[2:]
    parts = text.split('\x04')
    stdout = parts[0] if len(parts) > 0 else ''
    stderr = parts[1] if len(parts) > 1 else ''
    if stderr.strip():
        return stdout + "\n[STDERR]\n" + stderr
    return stdout

# 读取系统信息
info_code = """
import os, sys, gc
print("=== SYS INFO ===")
print("Impl:", sys.implementation)
try:
    from Maix import freq
    print("CPU/KPU:", freq.get_cpu(), freq.get_kpu())
except Exception as e:
    print("CPU/KPU: N/A", e)
print("Mem free:", gc.mem_free(), "alloc:", gc.mem_alloc())
print("FLASH:", os.listdir("/flash"))
"""
print(raw_exec(info_code))

# 逐个读取并备份 /flash 里的全部文件
flist_raw = raw_exec('import os\nprint(",".join(os.listdir("/flash")))').strip()
files = [f.strip() for f in flist_raw.split(",") if f.strip()]
print("=== BACKING UP FILES:", files, "===")

for fname in files:
    read_code = f"""
with open("/flash/{fname}", "r") as f:
    print(f.read())
"""
    content = raw_exec(read_code, timeout=6.0)
    with open(os.path.join(BACKUP_DIR, fname), "w", encoding="utf-8") as fp:
        fp.write(content)
    print(f"Saved: {BACKUP_DIR}/{fname} ({len(content)} bytes)")

s.write(b'\x02')
s.close()
print("=== DUMP DONE ===")
