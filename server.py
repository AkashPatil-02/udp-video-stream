import cv2
import socket
import math
import struct

UDP_IP = "10.111.206.120"
UDP_PORT = 8080
CHUNK_SIZE = 1400

sock = socket.socket(socket.AF_INET,socket.SOCK_DGRAM)

cap = cv2.VideoCapture(0)
frame_id= 0

print(f"[SENDER] Streaming to {UDP_IP}:{UDP_PORT}")

try:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.resize(frame,(640,480))
        _,encoded_img = cv2.imencode('.jpg',frame,[int(cv2.IMWRITE_JPEG_QUALITY), 50])
        raw_bytes = encoded_img.tobytes()

        total_bytes = len(raw_bytes)
        total_chunks = math.ceil(total_bytes/CHUNK_SIZE)

        for chunk_id in range(total_chunks):
            start = chunk_id*CHUNK_SIZE
            end = min(start + CHUNK_SIZE,total_bytes)
            chunk_data = raw_bytes[start:end]

            header = struct.pack('! IHH I',frame_id,total_chunks,chunk_id,len(chunk_data))
            sock.sendto(header + chunk_data,(UDP_IP,UDP_PORT))

        frame_id+=1

except KeyboardInterrupt:
    print("\n [SENDER] Stopped")


finally:
    cap.release()
    sock.close()