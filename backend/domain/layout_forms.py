from datetime import datetime
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

Code = Annotated[str, Field(pattern=r"^[A-Z][A-Z0-9-]{2,31}$")]
Description = Annotated[str, Field(min_length=3, max_length=140)]
FieldName = Literal[
    "aisle_m", "platform_m", "rail_gap_m", "crowd_depth", "sign_rise_m", "ambient_lux"
]
Seconds = Annotated[int, Field(ge=1, le=600)]


class ZoneSheet(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    code: Code
    venue_name: Description
    viewpoint: Description
    channel: Literal["street_edge", "square"]
    point_budget_seconds: Seconds


class BudgetSheet(BaseModel):
    point_budget_seconds: Seconds


class FieldCostSheet(BaseModel):
    seconds: Seconds


class SessionSheet(BaseModel):
    session_code: Code
    zone_code: Code
    starts_at: AwareDatetime
    rig_revision: Code


class ReadingSheet(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False)

    viewpoint_code: Code
    aisle_m: Annotated[float, Field(ge=0, le=20)]
    platform_m: Annotated[float, Field(ge=0, le=10)]
    rail_gap_m: Annotated[float, Field(ge=0, le=15)]
    crowd_depth: Annotated[float, Field(ge=0, le=50)]
    sign_rise_m: Annotated[float, Field(ge=0, le=15)]
    ambient_lux: Annotated[float, Field(ge=0, le=100000)]
    obstruction: bool


class TrialSheet(BaseModel):
    zone_code: Code
    sessions: Annotated[list[Code], Field(min_length=3, max_length=12)]


class ProtocolReview(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    note: Annotated[str, Field(min_length=8, max_length=400)]
    fields: Annotated[list[FieldName], Field(min_length=2, max_length=6)]
