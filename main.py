import struct
import serial
import time

SYNC = 0xAA

POOR_SIGNAL = 0x02
ATTENTION = 0x04
MEDITATION = 0x05
BLINK = 0x16
RAW_VALUE = 0x80
ASIC_EEG_POWER = 0x83


class MindWave:
    def __init__(self, device="/dev/rfcomm0", baudrate=57600):
        self.device = device
        self.baudrate = baudrate
        self.connect_serial()

        # データ
        self.raw_value = 0
        self.attention = 0
        self.meditation = 0
        
        self.delta = 0
        self.theta = 0
        self.low_alpha = 0
        self.high_alpha = 0
        self.low_beta = 0
        self.high_beta = 0
        self.low_gamma = 0
        self.mid_gamma = 0
        self.poor_signal = 0
        self.blink_strength = 0

    def connect_serial(self):
        while True:
            try:
                self.ser = serial.Serial(self.device, self.baudrate, timeout=2)
                self.ser.reset_input_buffer()
                print("Serial connected")
                break
            except Exception as e:
                print("Waiting for rfcomm...", e)
                time.sleep(2)

    def read_byte(self):
        try:
            b = self.ser.read(1)
            return b[0] if b else None
        except Exception:
            print("Reconnect serial...")
            self.connect_serial()
            return None

    def packet_parser(self):
        while True:
            p1 = self.read_byte()
            p2 = self.read_byte()

            if p1 is None or p2 is None:
                continue

            while not (p1 == SYNC and p2 == SYNC):
                p1 = p2
                p2 = self.read_byte()
                if p2 is None:
                    continue

            payload_length = self.read_byte()
            if payload_length is None:
                continue

            while payload_length == SYNC:
                payload_length = self.read_byte()

            payload = []
            checksum = 0

            for _ in range(payload_length):
                b = self.read_byte()
                if b is None:
                    return False
                payload.append(b)
                checksum += b

            checksum = (~checksum) & 0xFF

            received_checksum = self.read_byte()
            if received_checksum is None:
                return False

            if checksum != received_checksum:
                return False

            self.parse_payload(payload)
            return True

    def parse_payload(self, payload):
        i = 0
        length = len(payload)

        while i < length:
            code = payload[i]

            if code in (POOR_SIGNAL, ATTENTION, MEDITATION, BLINK):
                if i + 1 < length:
                    val = payload[i + 1]
                    if code == POOR_SIGNAL:
                        self.poor_signal = val
                    elif code == ATTENTION:
                        self.attention = val
                    elif code == MEDITATION:
                        self.meditation = val
                    elif code == BLINK:
                        self.blink_strength = val
                    i += 2
                    continue
                else:
                    break

            elif code == RAW_VALUE:
                if i + 3 < length:
                    self.raw_value = struct.unpack(">h", bytes(payload[i+2:i+4]))[0]
                    i += 4
                    continue
                else:
                    break

            elif code == ASIC_EEG_POWER:
                if i + 24 < length:
                    def read3(idx):
                        return (payload[idx] << 16) | (payload[idx+1] << 8) | payload[idx+2]

                    idx = i + 2
                    self.delta = read3(idx); idx += 3
                    self.theta = read3(idx); idx += 3
                    self.low_alpha = read3(idx); idx += 3
                    self.high_alpha = read3(idx); idx += 3
                    self.low_beta = read3(idx); idx += 3
                    self.high_beta = read3(idx); idx += 3
                    self.low_gamma = read3(idx); idx += 3
                    self.mid_gamma = read3(idx)

                    i += 26
                    continue
                else:
                    break

            else:
                i += 1

    def output(self):
        return f"{self.raw_value},{self.attention},{self.meditation},{self.delta},{self.theta},{self.low_alpha},{self.high_alpha},{self.low_beta},{self.high_beta},{self.low_gamma},{self.mid_gamma},{self.poor_signal},{self.blink_strength}"


if __name__ == "__main__":
    mw = MindWave()

    while True:
        if mw.packet_parser():
            print(mw.output())