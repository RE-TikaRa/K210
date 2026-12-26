import sensor, image, time
import  struct
from machine import Timer, PWM
tim1 = Timer(Timer.TIMER0, Timer.CHANNEL0, mode=Timer.MODE_PWM)
tim2 = Timer(Timer.TIMER0, Timer.CHANNEL1, mode=Timer.MODE_PWM)
ch1 = PWM(tim1, freq=500000, duty=100, pin=8, enable=False)
ch2 = PWM(tim2, freq=500000, duty=100, pin=15, enable=False)
ch1.disable()
ch2.disable()
thresholds = [(15, 91, 45, 75, 19, 50),
			  (15, 91, -59, -31, 19, 50),
			  (15, 97, -24, 36, -72, -20)]
sensor.reset()
sensor.set_pixformat(sensor.RGB565)
sensor.set_framesize(sensor.QVGA)
sensor.skip_frames(time = 2000)
clock = time.clock()
from fpioa_manager import fm
from machine import UART
fm.register(21,fm.fpioa.UART1_RX)
fm.register(20,fm.fpioa.UART1_TX)
uart_A = UART(UART.UART1, 9600, 8, None, 1, timeout=1000, read_buf_len=4096)
flg = 0
ch1.disable()
ch2.disable()
while(True):
	if flg != 0:
		read_data = uart_A.read()
		if read_data != None:
			print(read_data[0],read_data[1])
			if read_data[0] == 27 and read_data[1] == 48:
				print("Stop image recognition\r\n")
				flg = 0
				ch1.disable()
				ch2.disable()
	else:
		ch1.disable()
		ch2.disable()
	while(flg == 0):
		read_data = uart_A.read()
		if read_data != None:
			print(read_data[0],read_data[1])
			if read_data[0] == 27 and read_data[1] == 49:
				ch1.disable()
				ch2.disable()
				print("Start image recognition\r\n")
				buffer  =  struct.pack( "b" ,  0x06 )
				uart_A.write(buffer)
				flg = 1
			if read_data[0] == 27 and read_data[1] == 50:
				ch1.disable()
				ch2.disable()
				print("Start image recognition\r\n")
				buffer  =  struct.pack( "b" ,  0x06 )
				uart_A.write(buffer)
				flg = 2
	clock.tick()
	img = sensor.snapshot()
	if flg == 1:
		codes = img.find_qrcodes()
		for code in codes:
			_=img.draw_rectangle(code.rect())
			img.draw_string(2,2, code.payload(), color=(255,0,0), scale=2)
			print(code)
			uart_A.write(code.payload()+"\r")
			flg = 0
	if flg == 2:
		r_pos=0
		g_pos=0
		b_pos=0
		r_blobs =img.find_blobs([thresholds[0]], pixels_threshold=2025, area_threshold=2000)
		for blob in r_blobs:
			_= img.draw_rectangle(blob.rect(), color = (255, 0, 0))
			_= img.draw_cross(blob.cx(), blob.cy())
			r_pos = blob.cx()
		g_blobs =img.find_blobs([thresholds[1]], pixels_threshold=2025, area_threshold=2000)
		for blob in g_blobs:
			_= img.draw_rectangle(blob.rect(), color = (0, 255, 0))
			_= img.draw_cross(blob.cx(), blob.cy())
			g_pos = blob.cx()
		b_blobs =img.find_blobs([thresholds[2]], pixels_threshold=2025, area_threshold=2000)
		for blob in b_blobs:
			_= img.draw_rectangle(blob.rect(), color = (0, 0, 255))
			_= img.draw_cross(blob.cx(), blob.cy())
			b_pos = blob.cx()
		if r_pos != 0 and g_pos !=0 and b_pos !=0:
			if r_pos < g_pos < b_pos:
				print("rgb")
				uart_A.write("rgb\r")
				flg = 0
			elif r_pos < b_pos < g_pos:
				print("rbg")
				uart_A.write("rbg\r")
				flg = 0
			elif g_pos < r_pos < b_pos:
				print("grb")
				uart_A.write("grb\r")
				flg = 0
			elif g_pos < b_pos < r_pos:
				print("gbr")
				uart_A.write("gbr\r")
				flg = 0
			elif b_pos < r_pos < g_pos:
				print("brg")
				uart_A.write("brg\r")
				flg = 0
			elif b_pos < g_pos < r_pos:
				print("bgr")
				uart_A.write("bgr\r")
				flg = 0
		else:
			color_num = 0
			color_pos = 0
			color_str_1 = "\0"
			color_str_2 = "\0"
			if(r_pos != 0):
				color_num = color_num+1
				color_pos = r_pos
				color_str_1 = "r"
			if(g_pos != 0):
				color_num = color_num+1
				if(g_pos < color_pos):
					color_str_2 = color_str_1
					color_str_1 = "g"
					color_pos = g_pos
				else:
					if color_num == 1:
						color_str_1 = "g"
						color_pos = g_pos
					else:
						color_str_2 = "g"
			if(b_pos != 0):
				color_num = color_num+1
				if(b_pos < color_pos):
					color_pos = b_pos
					color_str_2 = color_str_1
					color_str_1 = "b"
				else:
					color_str_2 = "b"
			if(color_num == 2):
				print(color_str_1+color_str_2)
				uart_A.write(color_str_1+color_str_2+"\r")
				flg = 0

