from enum import Enum
from dataclasses import dataclass
from math import isfinite
from typing import Protocol

class SensorKind(Enum):
    TEMPERATURE = "tempearture"
    HUMIDITY = "humidity"
    PRESSURE = "pressure"

@dataclass(frozen = True)
class SensorReading():
    sensor_id: str
    kind: SensorKind
    value: float
    timestamp: str

    def __post__init__(self) -> None:
        if not self.sensor_id.strip():
            raise ValueError("Sensor Id cannot be empty")
        if not isfinite(self.value):
            raise ValueError("Value must be a finite number")
        if not self.timestamp.strip():
            raise ValueError("Timestamp cannot be empty")
        
class ReadingLog():
    def __init__(self) -> None:
        self._readings: list[SensorReading] = []
        self._by_sensor_id: dict[str, list[SensorReading]] = {}
        self._by_kind: dict[SensorKind, list[SensorReading]] = {}

    def __iter__(self):
        return iter(self._readings)

    def add(self, reading: SensorReading) -> None:
        self._readings.append(reading)
        sensor_readings = self._by_sensor_id.get(reading.sensor_id, [])
        sensor_readings.append(reading)
        self._by_sensor_id[reading.sensor_id] = sensor_readings

        self._by_kind.setdefault(reading.kind, []).append(reading)

    def __len__(self) -> int:
        return len(self._readings)
    
    @property
    def count(self) -> int:
        return len(self._readings)
    
    @property
    def sensor_count(self) -> int:
        return len(self._by_sensor_id)
    
    def readings_for_sensor(self, sensor: str):
        return [reading for reading in self._by_sensor_id.get(sensor, [])]
    
    def readings_for_kind(self, sensor: SensorKind): 
        return list(self._by_kind.get(sensor, []))
    
    def latest_per_sensor(self):
        latest = [
            max(readings, key = lambda reading: reading.timestamp)
            for readings in self._by_sensor_id.values()
        ]
        return sorted(latest, key = lambda reading: reading.sensor_id)
    

class ReadingParser(Protocol):
    def parse_line(self, line: str) -> SensorReading:
        ...

class PipeReadingParser():
    def parse_line(self, line: str) -> SensorReading:
        split_line = [part.strip() for part in line.split("|")]
        if len(split_line) != 4:
            raise ValueError("Line must be split in four parts")
        sensor_id, kind, value, timestamp = split_line
        return SensorReading(
            sensor_id = sensor_id,
            kind = SensorKind(kind.lower()),
            value = float(value),
            timestamp = timestamp,

        )
        
class CSVReadingParser():
    def parse_line(self, line: str) -> SensorReading:
        split_line = [part.strip() for part in line.split(",")]
        if len(split_line) != 4:
            raise ValueError("Line must be split in four parts")
        sensor_id, kind, value, timestamp = split_line
        return SensorReading(
            sensor_id = sensor_id,
            kind = SensorKind(kind.lower()),
            value = float(value),
            timestamp = timestamp,

        )
        
class AlertPolicy():
    def is_alert(self, sensor_reading: SensorReading, reading_log: ReadingLog) -> bool:
        raise NotImplementedError
    
class ThresholdAlertPolicy(AlertPolicy):
    def __init__(self, threshold: float) -> None:
        self._threshold: float = threshold
        
    def is_alert(self, sensor_reading: SensorReading, reading_log: ReadingLog) -> bool:
        return sensor_reading.value > self._threshold
    
class KindThresholdPolicy(AlertPolicy):
    def __init__(self, tresholds: dict[SensorKind, float]) -> None:
        self._tresholds = dict(tresholds)
    
    def is_alert(self, sensor_reading: SensorReading, reading_log: ReadingLog) -> bool:
        treshold = self._tresholds.get(sensor_reading.kind)
        if treshold is None:
            return False
        
        return sensor_reading.value > treshold 
    
class RepetedSensorAlertPolicy(AlertPolicy):
    def __init__(self, minimum_readings: int) -> None:
        self._minimum_readings: int = minimum_readings

    def is_alert(self, sensor_reading: SensorReading, reading_log: ReadingLog) -> bool:
        return len(reading_log.readings_for_sensor(sensor_reading.sensor_id)) > self._minimum_readings
    

def parse_many(parser:ReadingParser, lines: list[str]) -> list[SensorReading]:
    return [parser.parse_line(line) for line in lines]

def find_alerts(log:ReadingLog, policy:AlertPolicy) -> list[SensorReading]:
    return [reading for reading in log if policy.is_alert(reading, log)]


