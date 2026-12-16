"""SpotOn tap class."""

from typing import List

from hotglue_tap_sdk import Stream, Tap
from hotglue_tap_sdk import typing as th

from tap_spoton.streams import (
    LocationsStream,
    LocationsDetailsStream,
    MenuItemsStream,
    MenusStream,
    OrdersStream,
    PaidInOutsStream,
    TillsStream,
    VirtualTerminalTransactionsStream,
)

STREAM_TYPES = [
    LocationsStream,
    LocationsDetailsStream,
    OrdersStream,
    MenusStream,
    MenuItemsStream,
    PaidInOutsStream,
    TillsStream,
    VirtualTerminalTransactionsStream,
]


class TapSpotOn(Tap):
    """SpotOn tap class."""

    name = "tap-spoton"

    config_jsonschema = th.PropertiesList(
        th.Property(
            "client_id",
            th.StringType,
            required=True,
        ),
        th.Property(
            "client_secret",
            th.StringType,
            required=True,
        ),
        th.Property(
            "start_date",
            th.DateTimeType,
            description="The earliest record date to sync",
        ),
        th.Property(
            "locations",
            th.CustomType({"type": ["string", "array"], "items": {"type": "string"}}),
            required=True,
            description="Location IDs to sync, as a comma-delimited string or an array",
        ),
    ).to_dict()

    def discover_streams(self) -> List[Stream]:
        """Return a list of discovered streams."""
        return [stream_class(tap=self) for stream_class in STREAM_TYPES]


if __name__ == "__main__":
    TapSpotOn.cli()
