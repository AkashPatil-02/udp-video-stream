import cv2
import socket
import struct
import numpy as np
import time

UDP_IP = "0.0.0.0"
UDP_PORT = 8080
HEADER_SIZE = 12

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind((UDP_IP, UDP_PORT))

print(f"[RECEIVER] Listening on port {UDP_PORT}...")

current_frame_chunks = {}
expected_frame_id = 0

# Diagnostics tracking
start_time = time.time()
bytes_received_acc = 0

try:
    while True:
        packet, _ = sock.recvfrom(65535) # Max UDP buffer size
        if len(packet) < HEADER_SIZE:
            continue

        # Unpack binary header
        header = packet[:HEADER_SIZE]
        payload = packet[HEADER_SIZE:]
        
        frame_id, total_chunks, chunk_id, payload_size = struct.unpack('!IHH I', header)
        bytes_received_acc += len(packet)

        # Handle frame switching
        if frame_id > expected_frame_id:
            current_frame_chunks.clear()
            expected_frame_id = frame_id

        if frame_id == expected_frame_id:
            current_frame_chunks[chunk_id] = payload

            # If all chunks for this frame have arrived, reassemble and display
            if len(current_frame_chunks) == total_chunks:
                # Reconstruct full byte array in chunk order
                full_frame_bytes = b"".join([current_frame_chunks[i] for i in range(total_chunks) if i in current_frame_chunks])
                
                # Decode JPEG buffer to OpenCV image
                np_arr = np.frombuffer(full_frame_bytes, dtype=np.uint8)
                img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

                if img is not None:
                    # Print diagnostics every second
                    elapsed = time.time() - start_time
                    if elapsed >= 1.0:
                        mbps = (bytes_received_acc * 8) / (elapsed * 1024 * 1024)
                        cv2.putText(img, f"Throughput: {mbps:.2f} Mbps", (20, 40), 
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                        bytes_received_acc = 0
                        start_time = time.time()

                    cv2.imshow("UDP Live Stream Receiver", img)

                current_frame_chunks.clear()

        # Press 'q' to quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("\n[RECEIVER] Stopped.")
finally:
    cv2.destroyAllWindows()
    sock.close()