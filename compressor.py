THRESHOLD_COMPRESSED = 28
MAX_LENGTH_ENCODABLE = 65663

def get_raw_bytes(raw_string = None):
    return bytes.fromhex(raw_string.strip().removeprefix("0x").removeprefix("0X"))

def get_zero_bytes_encode(length = None):
    if length < 128:
        return int.to_bytes(length - 1, 1, byteorder="big")
    return b"\x7f" + int.to_bytes(length - 128, 2, byteorder="big")

def get_non_zero_bytes_encode(payload = None):
    length = len(payload)
    if length < 128:
        if length == 0:
            return b""
        return int.to_bytes(length + 127, 1, byteorder="big") + payload
    return b"\xff" + int.to_bytes(length - 128, 2, byteorder="big") + payload

def compress(raw_string = None):
    raw_bytes = get_raw_bytes(raw_string)
    result = bytearray()
    zero_bytes = 0
    non_zero_bytes = 0
    zero_bytes_offset = 0
    non_zero_bytes_offset = 0
    for i in range(len(raw_bytes)):
        single_byte = int(raw_bytes[i])
        if single_byte:
            non_zero_bytes += 1
            if non_zero_bytes > MAX_LENGTH_ENCODABLE:
                result += get_non_zero_bytes_encode(
                    raw_bytes[non_zero_bytes_offset : non_zero_bytes_offset + MAX_LENGTH_ENCODABLE]
                )
                non_zero_bytes -= MAX_LENGTH_ENCODABLE
                non_zero_bytes_offset += MAX_LENGTH_ENCODABLE
        else:
            zero_bytes += 1
            if zero_bytes > MAX_LENGTH_ENCODABLE:
                result += get_non_zero_bytes_encode(raw_bytes[non_zero_bytes_offset : zero_bytes_offset])
                result += get_zero_bytes_encode(MAX_LENGTH_ENCODABLE)
                zero_bytes -= MAX_LENGTH_ENCODABLE
                zero_bytes_offset += MAX_LENGTH_ENCODABLE
                non_zero_bytes_offset += MAX_LENGTH_ENCODABLE
        try:
            next_single_byte = int(raw_bytes[i + 1])
            is_swapping = (single_byte != 0) != (next_single_byte != 0)
            if is_swapping:
                if single_byte:
                    zero_bytes_offset = i + 1
                else:
                    if zero_bytes >= THRESHOLD_COMPRESSED:
                        result += get_non_zero_bytes_encode(raw_bytes[non_zero_bytes_offset : zero_bytes_offset])
                        result += get_zero_bytes_encode(zero_bytes)
                        zero_bytes = 0
                        non_zero_bytes = 0
                        non_zero_bytes_offset = i + 1
                    else:
                        non_zero_bytes += zero_bytes
                        zero_bytes = 0
        except Exception:
            if single_byte:
                result += get_non_zero_bytes_encode(raw_bytes[non_zero_bytes_offset : ])
            else:
                if zero_bytes >= THRESHOLD_COMPRESSED:
                    result += get_non_zero_bytes_encode(raw_bytes[non_zero_bytes_offset : zero_bytes_offset])
                    result += get_zero_bytes_encode(zero_bytes)
                else:
                    result += get_non_zero_bytes_encode(raw_bytes[non_zero_bytes_offset : ])
    return result
