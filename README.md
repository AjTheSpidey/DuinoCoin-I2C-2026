# Duino-Code I2C 2026

Duino-Code I2C 2026 is a Duino-Coin I2C mining setup for mixed small-board rigs.

The main build is an ESP8266/ESP32 master that watches the I2C bus for AVR miners. If no slaves are present, the ESP mines as a normal standalone miner. If slaves are plugged in later, it detects them and starts feeding them jobs. By default the ESP also mines while AVR slaves are active, using a small shared slice on ESP8266 and a larger slice on ESP32.

## What is included

- ESP8266/ESP32 automatic I2C master miner
- Arduino AVR I2C slave miner for Uno, Nano, Mega, Leonardo, Micro, and similar boards
- Raspberry Pi automatic I2C master
- Pico W / RP2040 WiFi MicroPython I2C master
- Arduino WiFiNINA I2C master
- UNO R4 WiFi / WiFiS3 I2C master
- PC-to-I2C bridge for no-WiFi microcontroller rigs
- STM32 I2C slave sketch
- RP2040 / Pico I2C slave sketch
- Experimental notes for master-to-master bridge setups

## ESP master behavior

The ESP master is automatic.

```text
No slaves detected  -> ESP mines mostly like a normal standalone ESP miner
Slaves detected     -> ESP mines lightly and controls the AVR I2C miners
Slaves removed      -> ESP returns to mostly solo mining
```

The I2C scan is cached so the sketch does not waste time probing every address on every loop.

Set `master_mines_with_i2c_slaves` to `false` if you want the fastest/stablest AVR-only I2C mode. On ESP8266, co-mining can lower AVR hashrate and add ping because WiFi, I2C, and hashing all share one core.

## Easy settings

Open:

```text
DuinoCoin_Esp_Async_Master/DuinoCoin_Esp_Async_Master.ino
```

Edit the block near the top:

```cpp
const char* user = "your_username";
const char* rig = "Duino-I2C-2026";
const char* mining_key = "";

const char* wifi_1_name = "your_wifi_name";
const char* wifi_1_pass = "your_wifi_password";
const char* wifi_2_name = "";
const char* wifi_2_pass = "";
const char* wifi_3_name = "";
const char* wifi_3_pass = "";

const bool master_only = false;
const bool auto_i2c_slaves = true;
const bool master_mines_with_i2c_slaves = true;
const bool master_turbo_when_solo = true;
const bool master_use_second_core = true;
const byte max_avr_miners = 16;
const unsigned long master_hash_us_master_only = 1000000;
const unsigned long master_hash_us_single = 250000;
const unsigned long master_hash_us_shared = DUCO_ESP8266 ? 3000 : 20000;
const unsigned long i2c_scan_empty_ms = 15000;
const unsigned long i2c_scan_active_ms = 30000;
const unsigned long i2c_read_timeout_ms = 60;
const unsigned long i2c_wire_clock = 100000;
const char* slave_miner_name = "Official AVR Miner 4.3";
```

Three WiFi profiles are supported. If all WiFi names are empty, the ESP tries saved WiFi credentials.

Set `master_only` to `true` when you want the ESP to behave like a maximum-effort standalone miner. That mode disables
I2C slave control, OLED setup, web dashboard startup, and OTA handling so the master spends more time hashing.

For fastest solo mining, keep `master_turbo_when_solo` enabled and increase `master_hash_us_single` carefully. Bigger
values mine harder when no I2C slaves are online, but web dashboard and OTA updates will respond less often.

On dual-core ESP32 boards, including ESP32-S3, `master_use_second_core` starts a second hash lane on the other core.
The ESP32 path now follows the official ESP miner style more closely: each active ESP mining lane uses its own pool
connection and job. The main lane still services WiFi, web, OTA, and I2C, while the second lane runs on the other core.

For AVR slave speed, keep `i2c_wire_clock` at `100000` first. `400000` can work with short wiring and good pullups, but Uno/Nano boards often become less reliable at that speed.

## Tuning and testing

There are several variables near the top of the master sketches because different rigs behave differently. They are meant
for testing, not because there is one perfect setting for every setup.

Useful variables to test:

- `master_only`: disables I2C and turns the WiFi controller into a standalone miner.
- `master_mines_with_i2c_slaves`: lets the WiFi controller mine while it also serves I2C slaves.
- `master_hash_us_shared`: controls how much time the master spends hashing while slaves are active.
- `i2c_wire_clock`: usually `100000` is safest for AVR slaves; `400000` can be faster but less stable.
- `i2c_read_timeout_ms`: raises or lowers how long the master waits for a slave result line.
- `i2c_scan_active_ms`: raises or lowers how often the master rescans while slaves are already online.
- `max_avr_miners`: controls the scanned slave address range.

For ESP8266 rigs, small `master_hash_us_shared` values usually protect slave speed and ping. For ESP32/S3 rigs, the master
can normally mine harder because it has more CPU headroom and a second-core lane.

## ESP master upload files

Open this folder in Arduino IDE:

```text
DuinoCoin_Esp_Async_Master
```

Keep all files in that folder:

```text
DuinoCoin_Esp_Async_Master.ino
DuinoCoin_MasterMiner.ino
DuinoCoin_MasterMiner.h
DuinoCoin_Clients.ino
DuinoCoin_Wire.ino
DuinoCoin_Pool.ino
DuinoCoin_oled.ino
DoinoCoin_AsyncWebServer.ino
DSHA1.h
Counter.h
```

Libraries commonly needed:

```text
ESPAsyncWebServer
ESPAsyncTCP or AsyncTCP
LittleFS
ESP8266 and ESP32 OLED driver for SSD1306 displays by ThingPulse
StreamString
```

The ESP master was compile-checked with `esp32:esp32:esp32`, `esp32:esp32:esp32s3`, and
`esp8266:esp8266:nodemcuv2`.

## AVR slave upload files

Open this folder in Arduino IDE:

```text
DuinoCoin_Arduino_Slave
```

Keep these files together:

```text
DuinoCoin_Arduino_Slave.ino
DuinoCoin_Utils.ino
DuinoCoin_Wire.ino
```

Libraries commonly needed:

```text
DuinoCoin
ArduinoUniqueID
Wire
```

The slave reports a board tag in its ID when the Arduino core exposes it, for example `UNO`, `NANO`, or `MEGA2560`.
It does not need the older StreamString/StreamJoin helper library.

## I2C wiring notes

- ESP8266 default I2C: SDA `GPIO4/D2`, SCL `GPIO5/D1`
- ESP32 default I2C: SDA `GPIO21`, SCL `GPIO22`
- AVR Uno/Nano: SDA `A4`, SCL `A5`
- All boards need common ground
- Use level shifting when mixing 3.3V masters with 5V slaves
- Keep wires short when running many boards

## Other folders

```text
DuinoCoin_RaspberryPi_I2C_Master
```

Python Raspberry Pi master. It has the same basic idea: local mining plus I2C slave control.

The Pi version uses separate processes and separate pool connections so multi-core boards can run more local miners
while I2C slave control stays separate. Its config also includes `master_only`.

```text
DuinoCoin_PicoW_WiFi_I2C_Master
DuinoCoin_Arduino_WiFiNINA_I2C_Master
DuinoCoin_UNO_R4_WiFi_I2C_Master
```

Experimental WiFi-capable microcontroller masters for Pico W/RP2040 WiFi, WiFiNINA boards, and UNO R4 WiFi/WiFiS3 boards.
They use the same basic modes as the ESP master: local mining, automatic I2C slave control, and an obvious `master_only`
switch. ESP32 remains the best-supported and fastest microcontroller master.

```text
DuinoCoin_PC_I2C_Bridge_Experimental
```

PC-hosted bridge for rigs where the microcontrollers do not have WiFi. A USB-connected bridge MCU controls the I2C slaves,
and the PC Python script handles the Duino-Coin pool connection.

```text
DuinoCoin_STM32_I2C_Slave
DuinoCoin_RP2040_I2C_Slave
```

Slave sketches for non-AVR boards using the same line protocol as the AVR slave. Library support varies by board core.

```text
DuinoCoin_MasterBridge_Experimental
```

Notes and a small serial status stub for master-to-master rigs.

## Status

This is a practical 2026 refresh of the older ESP I2C master idea. The ESP and Raspberry Pi master paths are the main targets. STM32, RP2040, and bridge folders are included for more specialized builds.

See `Resources/controller_support_matrix.md` for the hardware coverage list.

## Contributing

Fork the repo, make your changes in a branch, then open a pull request back here. In the pull request, describe what you
added or fixed, what board you tested, what settings you used, and any hashrate/ping/stability changes you noticed.

See `CONTRIBUTING.md` for the full checklist.

### Host reliability checks

Run `python -m unittest discover -s tests -v` on a regular PC to check the Python-side protocol and recovery behavior without hardware or a mining account. The tests cover waiting for a busy I2C slave, incomplete results, connection cleanup and automatic Raspberry Pi worker selection. Real I2C timing and the bridge MCU sketch still need a connected-board test.
