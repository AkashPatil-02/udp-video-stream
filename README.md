Low-Latency UDP Video Transport Engine

A lightweight, socket-level video streaming application built in Python. This project demonstrates real-time frame packetization, custom binary header serialization, MTU-compliant chunking, and UDP datagram transport without relying on high-level streaming abstractions (like WebRTC or RTSP).

---

## Key Features

* **Custom 12-Byte Binary Protocol:** Prepends custom metadata headers using Big-Endian network byte order (`struct.pack`) for cross-platform compatibility.
* **Application-Level Fragmentation:** Splits compressed video frames into safe 1400-byte chunks to prevent OS-level IP fragmentation across standard Ethernet interfaces (1500-byte MTU).
* **Low-Latency Transport:** Utilizes non-blocking UDP sockets (`SOCK_DGRAM`) to eliminate TCP Head-of-Line (HoL) blocking and retransmission delays.
* **Client-Side Packet Reassembly:** Dynamically reconstructs out-of-order byte streams using sequence-indexed map buffers.
* **Live Network Diagnostics:** Calculates real-time throughput (Mbps) and frame performance overlays on the receiver.

---
## Dependencies
 opencv-python, numpy

---

## Protocol Specification

Each UDP packet transmitted over the wire consists of a **fixed 12-byte binary header** followed by the JPEG frame chunk payload.

### Header Memory Layout (12 Bytes Total)

| Field | Type | Size | Description |
| :--- | :--- | :--- | :--- |
| `frame_id` | `uint32` | 4 Bytes | Sequential identifier for the current video frame |
| `total_chunks` | `uint16` | 2 Bytes | Total number of chunks required to complete the frame |
| `chunk_id` | `uint16` | 2 Bytes | Index of the current chunk (`0` to `total_chunks - 1`) |
| `payload_size` | `uint32` | 4 Bytes | Byte length of the following image payload chunk |

---

## Repository Structure

```text
.
├── sender.py       # Captures video, encodes to JPEG, packetizes, and transmits over UDP
├── receiver.py     # Listens on UDP port, unpacks binary headers, reassembles frames, and renders UI
└── README.md
