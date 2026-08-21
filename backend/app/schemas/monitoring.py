from typing import List, Optional
from pydantic import BaseModel

class MetricPoint(BaseModel):
    label: str
    cpu: float
    ram: float
    disk: float
    network: float
    timestamp: str

class DeviceMetricResponse(BaseModel):
    id: str
    device_id: str
    cpu_usage: float
    ram_usage: float
    disk_usage: float
    network_rx_mb: float
    network_tx_mb: float
    current_user: Optional[str] = None
    recorded_at: str

    class Config:
        from_attributes = True

class MonitoringOverviewResponse(BaseModel):
    avg_cpu: float
    avg_ram: float
    total_network_speed_mb: float
    uptime_percentage: float
    series: List[MetricPoint] = []
