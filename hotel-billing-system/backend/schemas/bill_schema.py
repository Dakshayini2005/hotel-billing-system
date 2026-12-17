"""Request and response shapes for the API. All *_paise values are integers."""
from typing import Union

from pydantic import BaseModel, StrictInt, StrictStr

# Strict types: a float such as 4500.5 is refused instead of being converted.
Number = Union[StrictInt, StrictStr]


class StayRequest(BaseModel):
    booking_id: StrictStr
    property: StrictStr = ""
    guest: StrictStr = ""
    room_type: StrictStr = ""
    check_in: StrictStr
    check_out: StrictStr
    rate_paise: Number
    discount_pct: Number = 0
    extras_paise: Number = 0


class BillResponse(BaseModel):
    booking_id: str
    property: str
    guest: str
    room_type: str
    check_in: str
    check_out: str
    rate_paise: int
    discount_pct: int
    nights: int
    room_charge_paise: int
    gst_pct: int
    room_gst_paise: int
    extras_paise: int
    extras_gst_paise: int
    amount_before_rounding_paise: int
    round_off_paise: int
    total_paise: int


class RejectResponse(BaseModel):
    source_file: str
    line_number: int
    booking_id: str
    reason: str


class UploadResponse(BaseModel):
    filename: str
    valid_count: int
    rejected_count: int
    rejects: list[RejectResponse]
