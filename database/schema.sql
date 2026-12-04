CREATE TABLE IF NOT EXISTS vehicle_detections (
    id BIGSERIAL PRIMARY KEY,
    vehicle_id BIGINT NOT NULL,
    vehicle_type VARCHAR(50) NOT NULL,
    color VARCHAR(30),
    detected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    direction VARCHAR(20)
);

CREATE INDEX IF NOT EXISTS idx_vehicle_detections_detected_at
    ON vehicle_detections (detected_at DESC);

CREATE INDEX IF NOT EXISTS idx_vehicle_detections_vehicle_id
    ON vehicle_detections (vehicle_id);