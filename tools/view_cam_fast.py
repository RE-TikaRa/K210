import serial, time, struct, cv2
import numpy as np

PORT = 'COM6'
FAST_BAUD = 1500000

s = serial.Serial(PORT, 115200, timeout=0.5)
s.dtr = False
s.rts = False
time.sleep(0.2)

for _ in range(15):
    s.write(b'\x03')
    time.sleep(0.08)
s.read_all()
s.write(b'\r\x01')
time.sleep(0.15)
s.read_all()

k210_code = f"""
import sensor, struct
from machine import UART
from fpioa_manager import fm

sensor.reset()
sensor.set_pixformat(sensor.RGB565)
sensor.set_framesize(sensor.QVGA)
sensor.skip_frames(time=300)

fm.register(4, fm.fpioa.UART2_RX)
fm.register(5, fm.fpioa.UART2_TX)
u = UART(UART.UART2, {FAST_BAUD}, 8, None, 1, timeout=100, read_buf_len=4096)

while True:
    b = sensor.snapshot().compress(quality=35).to_bytes()
    u.write(b'\\xaa\\x55' + struct.pack('<I', len(b)) + b)
"""
s.write(k210_code.encode('utf-8') + b'\x04')
time.sleep(0.6)
s.close()

s = serial.Serial(PORT, FAST_BAUD, timeout=0.2)
print(f"已切换到 {FAST_BAUD} bps，正在接收高速画面... 按 Q 退出")

buf = b''
t0 = time.time()
frames = 0
while True:
    chunk = s.read(16384)
    if chunk:
        buf += chunk
    while True:
        idx = buf.find(b'\xaa\x55')
        if idx == -1:
            if len(buf) > 20000:
                buf = b''
            break
        if len(buf) < idx + 6:
            break
        length = struct.unpack('<I', buf[idx+2:idx+6])[0]
        if length <= 0 or length > 50000:
            buf = buf[idx+2:]
            continue
        if len(buf) < idx + 6 + length:
            break
        jpg = buf[idx+6:idx+6+length]
        buf = buf[idx+6+length:]

        frame = cv2.imdecode(np.frombuffer(jpg, dtype=np.uint8), cv2.IMREAD_COLOR)
        if frame is not None:
            frames += 1
            fps = frames / max(time.time() - t0, 0.001)
            cv2.putText(frame, f"FPS: {fps:.1f}  {length}B", (8, 22),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            cv2.imshow('Maix-Bit High-Speed (1.5Mbps)', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

s.close()
cv2.destroyAllWindows()
