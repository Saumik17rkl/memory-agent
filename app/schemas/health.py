from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Literal
from datetime import datetime


class HealthCheckResponse(BaseModel):
    """
    Response model for /health endpoint.
    """

    status: Literal["healthy", "unhealthy"] = Field(
        ...,
        description="Overall health status of the service"
    )

    checks: Dict[str, str] = Field(
        ...,
        description="Individual component health checks"
    )

    version: str = Field(
        default="1.0.0",
        description="Service version"
    )

    timestamp: str = Field(
        default_factory=lambda: datetime.utcnow().isoformat(),
        description="UTC timestamp of the health check"
    )

    model_config = ConfigDict(
        from_attributes=True,
        extra="forbid"
    )
