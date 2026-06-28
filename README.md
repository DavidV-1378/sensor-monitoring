# Sensor Monitoring

Build a sensor monitoring system with parsers and alert policies.

Different line formats should use polymorphism. Different alert rules should use alert-policy polymorphism.

## Requierments:

### 1. Sensor kind

Enum sensor kind with: `TEMPERATURE`, `HUMIDITY`, `PRESSURE`

### 2. Sensor reading

Create sensor reading class with `sensor_id`, `kind`, `value` and `timestamp`

Validate non-empty

### 3. Reading log

Create class `ReadingLog` that:
- stores readings
- mantains indexes by sensor_id and kind
- is iterable
- supports len(log)
- exposes properties: `count` and `sensor_count`
- exposes methods: `readings_for_sensor`, `readings_for_kind` and `latest_per_sensor`

### 4. Reading parsers with protocol

Create `ReadingParser` protocol with:
- parse_line: line(str) -> SensorReading:
 Create parser_classes:
- PipeReadingParser
- CSVReadingParser
- Parser classes should not inherit from ReadingParser

### 5 Alert policies with inheritance

Create base class `AlertPolicy` with:
- is_alert
 Create subclasses:
- `ThresholdAlertPolicy`
- `KindThresholdAlertPolicy`
- `RepeatedSensorAlertPolicy`

### 6. Helper functions

Create:
- `parse_many(parser:ReadingParser, lines: list[str]) -> list[SensorReading]`
- `find_alerts(log:ReadingLog, policy:AlertPolicy) -> list[SensorReading]`

### 7. Tests

Write tests for:
- Both parser classes
- Parser protocol usage
- Log indexes 
- Latest Readings
- All alert policies
- Alert policy inheritance usage for find alerts