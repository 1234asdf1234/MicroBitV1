#!/usr/bin/env python3
"""Merge multiple Intel HEX files into a single sorted Intel HEX file.

Uses only the Python 3 standard library to replace srec_cat for micro:bit V1
builds (bootloader + SoftDevice + application).
"""

import argparse
import sys
from typing import Dict, List, Optional, Tuple


def format_record(address: int, record_type: int, data: bytes) -> str:
    length = len(data)
    header = bytes([length, (address >> 8) & 0xFF, address & 0xFF, record_type])
    payload = header + data
    checksum = (-sum(payload)) & 0xFF
    return ":" + payload.hex().upper() + f"{checksum:02X}\n"


def parse_hex_file(
    path: str,
    memory: Dict[int, int],
    start_address: Optional[int],
) -> Optional[int]:
    base_address = 0
    saw_eof = False

    with open(path, "r", encoding="ascii") as handle:
        for line_num, raw_line in enumerate(handle, start=1):
            line = raw_line.strip()
            if not line:
                continue
            if not line.startswith(":"):
                raise ValueError(f"{path}:{line_num}: expected ':' at start of Intel HEX record")
            hex_body = line[1:]
            if len(hex_body) < 10 or len(hex_body) % 2 != 0:
                raise ValueError(f"{path}:{line_num}: malformed record length")
            try:
                raw = bytes.fromhex(hex_body)
            except ValueError as exc:
                raise ValueError(f"{path}:{line_num}: invalid hex characters") from exc

            byte_count = raw[0]
            offset = (raw[1] << 8) | raw[2]
            record_type = raw[3]
            data = raw[4:-1]

            if len(data) != byte_count:
                raise ValueError(
                    f"{path}:{line_num}: byte count mismatch (header={byte_count}, actual={len(data)})"
                )
            if (sum(raw) & 0xFF) != 0:
                raise ValueError(f"{path}:{line_num}: checksum mismatch")

            if record_type == 0x00:  # Data
                for idx, byte_val in enumerate(data):
                    addr = base_address + ((offset + idx) & 0xFFFF)
                    if addr in memory:
                        raise ValueError(
                            f"{path}:{line_num}: overlapping data at address 0x{addr:08X}"
                        )
                    memory[addr] = byte_val
            elif record_type == 0x01:  # End of File
                saw_eof = True
                break
            elif record_type == 0x02:  # Extended Segment Address
                if byte_count != 2:
                    raise ValueError(f"{path}:{line_num}: invalid length for record type 02")
                base_address = int.from_bytes(data, "big") << 4
            elif record_type == 0x03:  # Start Segment Address
                if byte_count != 4:
                    raise ValueError(f"{path}:{line_num}: invalid length for record type 03")
                if start_address is None:
                    cs = (data[0] << 8) | data[1]
                    ip = (data[2] << 8) | data[3]
                    start_address = (cs << 4) + ip
            elif record_type == 0x04:  # Extended Linear Address
                if byte_count != 2:
                    raise ValueError(f"{path}:{line_num}: invalid length for record type 04")
                base_address = int.from_bytes(data, "big") << 16
            elif record_type == 0x05:  # Start Linear Address
                if byte_count != 4:
                    raise ValueError(f"{path}:{line_num}: invalid length for record type 05")
                if start_address is None:
                    start_address = int.from_bytes(data, "big")
            else:
                raise ValueError(f"{path}:{line_num}: unsupported record type 0x{record_type:02X}")

    if not saw_eof:
        raise ValueError(f"{path}: missing EOF record (:00000001FF)")

    return start_address


def iter_chunks(memory: Dict[int, int], max_bytes: int = 16) -> List[Tuple[int, bytes]]:
    if not memory:
        return []
    addresses = sorted(memory.keys())
    chunks: List[Tuple[int, bytes]] = []

    chunk_start = addresses[0]
    chunk_bytes = bytearray([memory[chunk_start]])
    prev_addr = chunk_start

    for addr in addresses[1:]:
        same_segment = (addr >> 16) == (chunk_start >> 16)
        contiguous = addr == prev_addr + 1
        if contiguous and same_segment and len(chunk_bytes) < max_bytes:
            chunk_bytes.append(memory[addr])
        else:
            chunks.append((chunk_start, bytes(chunk_bytes)))
            chunk_start = addr
            chunk_bytes = bytearray([memory[addr]])
        prev_addr = addr

    chunks.append((chunk_start, bytes(chunk_bytes)))
    return chunks


def write_hex_file(
    output_path: str,
    memory: Dict[int, int],
    start_address: Optional[int],
    max_bytes: int = 16,
) -> None:
    current_upper16: Optional[int] = None
    with open(output_path, "w", encoding="ascii", newline="\n") as out:
        for addr, data in iter_chunks(memory, max_bytes=max_bytes):
            upper16 = (addr >> 16) & 0xFFFF
            if upper16 != current_upper16:
                out.write(format_record(0, 0x04, upper16.to_bytes(2, "big")))
                current_upper16 = upper16
            out.write(format_record(addr & 0xFFFF, 0x00, data))

        if start_address is not None:
            out.write(format_record(0, 0x05, start_address.to_bytes(4, "big")))
        out.write(format_record(0, 0x01, b""))


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(description="Merge Intel HEX files.")
    parser.add_argument("-o", "--output", required=True, help="Output Intel HEX file path")
    parser.add_argument(
        "--bytes-per-line",
        type=int,
        default=16,
        help="Maximum data bytes per Intel HEX record (default: 16)",
    )
    parser.add_argument("inputs", nargs="+", help="Input Intel HEX files")
    args = parser.parse_args(argv)

    if not 1 <= args.bytes_per_line <= 255:
        parser.error("--bytes-per-line must be between 1 and 255")

    memory: Dict[int, int] = {}
    start_address: Optional[int] = None

    try:
        for input_path in args.inputs:
            start_address = parse_hex_file(input_path, memory, start_address)
        write_hex_file(args.output, memory, start_address, max_bytes=args.bytes_per_line)
    except (OSError, ValueError) as exc:
        print(f"merge_hex.py error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
