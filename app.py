from models import *


lines = [
    "01|temperature|35.5|2026-07-21T10:00:00",
    "02|humidity|50.0|2026-07-21T10:01:00",
    "01|temperature|40.0|2026-07-21T10:02:00",
    "03|pressure|90.0|2026-07-21T10:03:00",
]

parser = PipeReadingParser()
readings = parse_many(parser, lines)
log = ReadingLog()
for reading in readings:
    log.add(reading)

print("total readings =", log.count)
print("sensor count=", log.sensor_count)
print("\n latest per sensor:")
for reading in log.latest_per_sensor():
    print(reading.sensor_id, reading.kind.value, reading.value, reading.timestamp)

print("\n alerts over 40.0:")
policy = ThresholdAlertPolicy(40.0)

for reading in find_alerts(log, policy):
    print(reading.sensor_id, reading.kind.value, reading.value, reading.timestamp)

print("\n kind based alerts:")
policy = KindThresholdPolicy(
    {
        SensorKind.TEMPERATURE: 35.0,
        SensorKind.HUMIDITY: 70.0,
        SensorKind.PRESSURE: 70.0
    }
)

for reading in find_alerts(log, policy):
    print(reading.sensor_id, reading.kind.value, reading.value, reading.timestamp)