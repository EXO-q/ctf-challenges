from scapy.all import IP, TCP, Raw, wrpcap
from pathlib import Path
from random import randint

# ===== CONSTANTS =====

WDIR = Path(__file__).parent

# ===== PARAMETERS =====

N_PACKETS: int = 4
INPUT_BIN: Path = WDIR / "shellcode.bin"
OUTPUT_PCAP: Path = WDIR / "capture.pcap"

SOURCE: str = "10.10.0.47"
DESTINATION: str = "10.10.0.211"

SOURCE_PORT: int = 4444
DESTINATION_PORT: int = 8080

# ===== BIN EXTRACTION  =====

with INPUT_BIN.open("rb") as file:
    raw_asm: bytes = file.read()

total_size: int = len(raw_asm)
fragment_size: int = (total_size + N_PACKETS - 1) // N_PACKETS
fragments: list[bytes] = [
    raw_asm[i:i + fragment_size]
    for i in range(0, total_size, fragment_size)
]

# ===== THREE-WAY HANDSHAKE =====

packets = []

seq_client: int = randint(0, 2**32 - 1)
seq_server: int = randint(0, 2**32 - 1)

# 1) SYN
syn = (
    IP(src=SOURCE, dst=DESTINATION)
    / TCP(
        sport=SOURCE_PORT,
        dport=DESTINATION_PORT,
        flags="S",
        seq=seq_client
    )
)
packets.append(syn)

# 2) SYN-ACK
synack = (
    IP(src=DESTINATION, dst=SOURCE)
    / TCP(
        sport=DESTINATION_PORT,
        dport=SOURCE_PORT,
        flags="SA",
        seq=seq_server,
        ack=seq_client + 1
    )
)
packets.append(synack)

# 3) ACK
ack = (
    IP(src=SOURCE, dst=DESTINATION)
    / TCP(
        sport=SOURCE_PORT,
        dport=DESTINATION_PORT,
        flags="A",
        seq=seq_client + 1,
        ack=seq_server + 1
    )
)
packets.append(ack)

# ===== DATA PACKETS =====

new_seq = seq_client + 1

for frgmt in fragments:
    pkt = (
        IP(src=SOURCE, dst=DESTINATION)
        / TCP(
            sport=SOURCE_PORT,
            dport=DESTINATION_PORT,
            flags="PA",
            seq=new_seq,
            ack=seq_server + 1
        )
        / Raw(load=frgmt)
    )
    packets.append(pkt)
    new_seq += len(frgmt)

# ===== CONNECTION TEARDOWN =====

# 4) FIN-ACK (client)
client_fin = (
    IP(src=SOURCE, dst=DESTINATION)
    / TCP(
        sport=SOURCE_PORT,
        dport=DESTINATION_PORT,
        flags="FA",
        seq=new_seq,
        ack=seq_server + 1
    )
)
packets.append(client_fin)

# 5) ACK (server)
server_ack = (
    IP(src=DESTINATION, dst=SOURCE)
    / TCP(
        sport=DESTINATION_PORT,
        dport=SOURCE_PORT,
        flags="A",
        seq=seq_server + 1,
        ack=new_seq + 1
    )
)
packets.append(server_ack)

# 6) FIN-ACK (server)
server_fin_ack = (
    IP(src=DESTINATION, dst=SOURCE)
    / TCP(
        sport=DESTINATION_PORT,
        dport=SOURCE_PORT,
        flags="FA",
        seq=seq_server + 1,
        ack=new_seq + 1
    )
)
packets.append(server_fin_ack)

# 7) ACK (client)
client_ack = (
    IP(src=SOURCE, dst=DESTINATION)
    / TCP(
        sport=SOURCE_PORT,
        dport=DESTINATION_PORT,
        flags="A",
        seq=new_seq + 1,
        ack=seq_server + 2
    )
)
packets.append(client_ack)

# ===== RESULTS ======

wrpcap(OUTPUT_PCAP, packets)

print(f"PCAP generado: {OUTPUT_PCAP}")
print(f"Paquetes totales: {len(packets)}")