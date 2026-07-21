from models import *
import pytest

def build_log() -> ReadingLog:
    log = ReadingLog()
    log.add(SensorReading("01" , SensorKind.TEMPERATURE, 34.0, "2026-07-11T10:00:00"))
    log.add(SensorReading("01" , SensorKind.TEMPERATURE, 36.5, "2026-07-11T10:01:00"))
    log.add(SensorReading("02" , SensorKind.HUMIDITY, 80.0, "2026-07-11T10:00:00"))
    log.add(SensorReading("03" , SensorKind.PRESSURE, 100.0, "2026-07-11T10:00:00"))
    return log

def test_pipe_reading_parser_valid_line() -> None:
    parser = PipeReadingParser()
    reading = parser.parse_line("01 | temperature | 35.5 | 2026-07-11T10:00:00")
    assert reading.sensor_id == "01"
    assert reading.kind is SensorKind.TEMPERATURE
    assert reading.value == 35.5
    assert reading.timestamp == "2026-07-11T10:00:00"

def test_csv_reading_parser_valid() -> None:
    parser = CSVReadingParser()
    reading = parser.parse_line("01 , temperature , 35.5 , 2026-07-11T10:00:00")
    assert reading.sensor_id == "01"
    assert reading.kind is SensorKind.TEMPERATURE
    assert reading.value == 35.5
    assert reading.timestamp == "2026-07-11T10:00:00"

def test_parser_reject_bad_line() -> None:
    parser = PipeReadingParser()
    with pytest.raises(ValueError):
        parser.parse_line("bad_line")
    
def test_reading_validation() -> None:
    with pytest.raises(ValueError):
        SensorReading(" " , SensorKind.TEMPERATURE, 34.0, "2026-07-11T10:00:00")
    with pytest.raises(ValueError):
        SensorReading("02" , SensorKind.TEMPERATURE, 34.0, " ")

def test_parse_many_uses_parse_protocol() -> None:
    lines = [
            "01 | temperature | 35.5 | 2026-07-11T10:00:00",
            "02 | humidity | 75 | 2026-07-11T11:00:00"
             ]
    readings = parse_many(PipeReadingParser(), lines)
    assert len(readings) == 2
    assert [reading.sensor_id for reading in readings] == ["01", "02"]

def test_latest_readings_per_sensor() -> None:
    log = build_log()
    latest = log.latest_per_sensor()
    result = [(reading.sensor_id, reading.value, reading.timestamp) for reading in latest]
    assert result == [
        ("01", 36.5, "2026-07-11T10:01:00"),
        ("02", 80.0, "2026-07-11T10:00:00"),
        ("03", 100.0, "2026-07-11T10:00:00")              
        ]
    
def test_threshold_alert_policy() -> None:
    log = build_log()
    policy = ThresholdAlertPolicy(75.0)
    alert = find_alerts(log, policy)
    assert [reading.sensor_id for reading in alert] == ["02", "03"]

def test_kind_threshold_alert_policy() -> None:
    log = build_log()
    policy = KindThresholdPolicy(
        {
            SensorKind.TEMPERATURE: 35.0,
            SensorKind.HUMIDITY: 70.0,
            SensorKind.PRESSURE: 70.0
        }
    )
    alert = find_alerts(log, policy)
    assert [
        (reading.sensor_id, reading.kind, reading.value) for reading in alert
    ] == [
        ("01", SensorKind.TEMPERATURE, 36.5),
        ("02", SensorKind.HUMIDITY, 80.0),
        ("03", SensorKind.PRESSURE, 100.0)
    ]

def test_repated_sensor_alert_policy() -> None:
    log = build_log()
    policy = RepetedSensorAlertPolicy(1)
    alert = find_alerts(log, policy)
    assert [reading.sensor_id for reading in alert] == ["01", "01"]

def test_alert_policies_used_polymorphically() -> None:
    log = build_log()
    policies = [
        ThresholdAlertPolicy(90.0),
        KindThresholdPolicy(
            {SensorKind.TEMPERATURE: 35.0
             }),
        RepetedSensorAlertPolicy(1)
        
        ]
    results = [[reading.sensor_id for reading in find_alerts(log, policy)] for policy in policies]
    assert results == [
        ["03"],
        ["01"],
        ["01", "01"]
    ]
