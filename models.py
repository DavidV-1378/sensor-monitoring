from enum import Enum
from dataclasses import dataclass
from math import isfinite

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