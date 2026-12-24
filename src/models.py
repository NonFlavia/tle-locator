from pydantic import BaseModel, Field


class SatellitePosition(BaseModel):
    name: str
    catalog_number: int = Field(ge=0)
    latitude_deg: float = Field(ge=-90, le=90)
    longitude_deg: float = Field(ge=-180, le=180)
    height_km: float = Field(ge=0)
    # a position means nothing without the moment it refers to
    time_utc: str
    tle_epoch_utc: str

