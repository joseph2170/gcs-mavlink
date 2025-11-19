from pymavlink import mavutil
import time
import random

print("Starting MAVLink Telemetry Simulator...")

master = mavutil.mavlink_connection('udpout:127.0.0.1:14550')
start_time = time.time()
msgid = 0

while True:
    msgid += 1

    # Random walk
    lat = 12.9716 + random.uniform(-0.0001, 0.0001)
    lon = 77.5946 + random.uniform(-0.0001, 0.0001)
    alt = random.uniform(5, 30)
    groundspeed = random.uniform(1, 5)
    battery = random.uniform(20, 100)

    time_boot_ms = int((time.time() - start_time) * 1000)

    # GLOBAL POSITION
    master.mav.global_position_int_send(
        time_boot_ms,
        int(lat * 1e7),
        int(lon * 1e7),
        int(alt * 1000),
        int(alt * 1000),
        0, 0, 0,
        0
    )

    # VFR HUD
    master.mav.vfr_hud_send(
        int(groundspeed * 100),
        int(groundspeed * 100),
        0,
        50,
        int(alt),
        0
    )

    # SYS STATUS (15 args)
    master.mav.sys_status_send(
        0,        # sensors_present
        0,        # sensors_enabled
        0,        # sensors_health
        0,        # load
        0,        # voltage_battery
        0,        # current_battery
        int(battery),  # battery_remaining
        0,        # drop_rate_comm
        0,        # errors_comm
        0,        # errors_count1
        0,        # errors_count2
        0,        # errors_count3
        0         # errors_count4
    )

    print("Sent MAVLink packet:", msgid)
    time.sleep(1)
