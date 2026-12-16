"""Stream type classes for tap-spoton."""

from datetime import date
from typing import Any, Dict, Iterable, Optional

import requests
from hotglue_tap_sdk import typing as th

from tap_spoton.client import SpotOnStream
from tap_spoton.schema_helpers.schedules import (
    day_times_object,
    schedule_object,
    schedule_overrides_string,
    schedule_string,
)
from tap_spoton.schema_helpers.prices import prices
from tap_spoton.schema_helpers.orders import taxes_schema, line_items_schema

class LocationsStream(SpotOnStream):
    """Define custom stream."""

    name = "locations"
    path = "/locations"
    primary_keys = ["id"]
    replication_key = None
    schema = th.PropertiesList(
        th.Property("id", th.StringType),
    ).to_dict()

    def get_records(self, context: Optional[dict] = None) -> Iterable[dict]:
        """Get records from the API."""
        locations = self.config["locations"]
        if isinstance(locations, str):
            locations = locations.split(",")
        for location in locations:
            location = location.strip()
            if location:
                yield {"id": location}

    def get_child_context(self, record: dict, context: Optional[dict] = None) -> dict:
        """Get child context from the API."""
        return {"location_id": record["id"]}


class LocationsDetailsStream(SpotOnStream):
    """Define custom stream."""

    name = "locations_details"
    path = "business/v1/locations/{location_id}"
    primary_keys = ["id"]
    parent_stream_type = LocationsStream
    records_jsonpath = "$.location"
    pagination = False

    schema = th.PropertiesList(
        th.Property("id", th.StringType),
        th.Property("location_id", th.StringType),
        th.Property("name", th.StringType),
        th.Property("email", th.StringType),
        th.Property("phone", th.StringType),
        th.Property(
            "address",
            th.ObjectType(
                th.Property("address_line_1", th.StringType),
                th.Property("address_line_2", th.StringType),
                th.Property("city", th.StringType),
                th.Property("state", th.StringType),
                th.Property("zip", th.StringType),
                th.Property("country", th.StringType),
            ),
        ),
        th.Property(
            "geolocation",
            th.ObjectType(
                th.Property("latitude", th.NumberType),
                th.Property("longitude", th.NumberType),
            ),
        ),
        th.Property("timezone", th.StringType),
        th.Property(
            "business_hours",
            th.ObjectType(
                th.Property(
                    "day_times",
                    day_times_object,
                )
            ),
        ),
        th.Property(
            "business_special_hours",
            th.ArrayType(
                th.ObjectType(
                    th.Property(
                        "date",
                        th.ObjectType(
                            th.Property("year", th.IntegerType),
                            th.Property("month", th.IntegerType),
                            th.Property("day", th.IntegerType),
                        ),
                    ),
                    th.Property("is_unavailable", th.BooleanType),
                    th.Property(
                        "schedule",
                        schedule_object,
                    ),
                )
            ),
        )
    ).to_dict()


class OrdersStream(SpotOnStream):
    """Define orders stream."""

    name = "orders"
    path = "reporting/v1/locations/{location_id}/orders"
    primary_keys = ["id"]
    replication_key = "last_updated_at"
    parent_stream_type = LocationsStream
    records_jsonpath = "$.orders[*]"

    schema = th.PropertiesList(
        th.Property("id", th.StringType),
        th.Property("location_id", th.StringType),
        th.Property("source", th.StringType),
        th.Property("fulfillment_type", th.StringType),
        th.Property(
            "line_items",
            th.ArrayType(
                line_items_schema,
            ),
        ),
        th.Property(
            "payments",
            th.ArrayType(
                th.ObjectType(
                    th.Property("id", th.StringType),
                    th.Property("type", th.StringType),
                    th.Property("amount", th.NumberType),
                    th.Property("is_refund", th.BooleanType),
                    th.Property("is_void", th.BooleanType),
                    th.Property("order_payment_id", th.StringType),
                    th.Property("ledger_id", th.StringType),
                    th.Property("card_type", th.StringType),
                    th.Property("last_4_digits", th.StringType),
                    th.Property("tips_amount", th.NumberType),
                    th.Property("tip_deduction_amount", th.NumberType),
                    th.Property("fees_amount", th.NumberType),
                    th.Property("surcharges", th.ArrayType(th.ObjectType(
                        th.Property("id", th.StringType),
                        th.Property("name", th.StringType),
                        th.Property("amount", th.NumberType),
                    ))),
                    th.Property("sub_type", th.StringType),
                )
            ),
        ),
        th.Property(
            "totals",
            th.ObjectType(
                th.Property("subtotal", th.NumberType),
                th.Property("tip_total", th.NumberType),
                th.Property("discounts_total", th.NumberType),
                th.Property("tax_total", th.NumberType),
                th.Property("grand_total", th.NumberType),
                th.Property("modifiers_amount", th.NumberType),
                th.Property("autogratuity_amount", th.NumberType),
                th.Property("fees_revenue_amount", th.NumberType),
                th.Property("payments_amount", th.NumberType),
                th.Property("liabilities_amount", th.NumberType),
                th.Property("voids_amount", th.NumberType),
                th.Property("gross_sales_amount", th.NumberType),
                th.Property("net_sales_amount", th.NumberType),
                th.Property("inclusive_taxes_amount", th.NumberType),
                th.Property("exclusive_taxes_amount", th.NumberType),
                th.Property("has_returns", th.BooleanType),
                th.Property("items_discounts_amount", th.NumberType),
                th.Property("liabilities_discounts_amount", th.NumberType),
                th.Property("credit_card_surcharges_amount", th.NumberType),
                th.Property("rounding_amount", th.NumberType),
                th.Property("revenue_amount", th.NumberType),
                th.Property("taxes_collected_amount", th.NumberType),
                th.Property("inclusive_taxes_collected_amount", th.NumberType),
                th.Property("exclusive_taxes_collected_amount", th.NumberType),
                th.Property("facilitator_tax_adjustment_amount", th.NumberType),
                th.Property("payments_collected_amount", th.NumberType),
                th.Property("payments_uncollected_amount", th.NumberType),
            ),
        ),
        th.Property(
            "discounts",
            th.ArrayType(
                th.ObjectType(
                    th.Property("id", th.StringType),
                    th.Property("name", th.StringType),
                    th.Property("amount", th.NumberType),
                    th.Property("order_discount_id", th.StringType),
                    th.Property("discount_reason", th.StringType),
                    th.Property("parent_id", th.StringType),
                    th.Property("parent_type", th.StringType),
                )
            ),
        ),
        th.Property("created_at", th.DateTimeType),
        th.Property("last_updated_at", th.DateTimeType),
        th.Property("closed_at", th.DateTimeType),
        th.Property(
            "taxes",
            th.ArrayType(
                taxes_schema,
            ),
        ),
        th.Property(
            "employee",
            th.ObjectType(
                th.Property(
                    "owned_by",
                    th.ObjectType(
                        th.Property("id", th.StringType),
                        th.Property("name", th.StringType),
                    ),
                )
            ),
        ),
        th.Property("table_number", th.StringType),
        th.Property("guest_count", th.IntegerType),
        th.Property("fiscal_date", th.DateType),
        th.Property("order_time_zone", th.StringType),
        th.Property("order_type", th.StringType),
        th.Property("original_order_id", th.StringType),
        th.Property("original_order_number", th.StringType),
        th.Property("open_daypart", th.StringType),
        th.Property("station_id", th.StringType),
        th.Property("released_at", th.DateTimeType),
        th.Property("liabilities", th.ArrayType(th.ObjectType(
            th.Property("id", th.StringType),
            th.Property("name", th.StringType),
            th.Property("amount", th.NumberType),
            th.Property("quantity", th.NumberType),
        ))),
        th.Property("voided_line_items", th.ArrayType(line_items_schema)),
        th.Property("checks", th.ArrayType(th.ObjectType(
            th.Property("id", th.StringType),
            th.Property("payments_uncollected", th.NumberType),
            th.Property("gratuity_amount", th.NumberType),
            th.Property("auto_gratuity_taxes", th.ArrayType(
                th.ObjectType(
                    th.Property("tax_id", th.StringType),
                    th.Property("tax_name", th.StringType),
                    th.Property("percentage", th.NumberType),
                    th.Property("amount", th.NumberType),
                )
            )),
            th.Property("guests", th.ArrayType(
                th.ObjectType(
                    th.Property("id", th.StringType),
                    th.Property("name", th.StringType),
                    th.Property("check_id", th.StringType),
                    th.Property("items", th.ArrayType(line_items_schema)),
                    th.Property("void_items", th.ArrayType(line_items_schema)),
                )
            )),
        ))),
        th.Property("fees", th.ArrayType(th.ObjectType(
            th.Property("id", th.StringType),
            th.Property("name", th.StringType),
            th.Property("order_fee_id", th.StringType),
        ))),
        th.Property("customer", th.ObjectType(
            th.Property("id", th.StringType),
            th.Property("first_name", th.StringType),
            th.Property("last_name", th.StringType),
            th.Property("email", th.StringType),
            th.Property("phone", th.StringType),
            th.Property("address", th.StringType),
            th.Property("city", th.StringType),
            th.Property("state", th.StringType),
            th.Property("zip", th.StringType),
        )),
    ).to_dict()


class MenusStream(SpotOnStream):
    """Define orders stream."""

    name = "menus"
    path = "menu/v1/locations/{location_id}/menus"
    primary_keys = ["id"]
    parent_stream_type = LocationsStream
    records_jsonpath = "$.menus[*]"

    schema = th.PropertiesList(
        th.Property("id", th.StringType),
        th.Property("location_id", th.StringType),
        th.Property("name", th.StringType),
        th.Property("active", th.BooleanType),
        th.Property(
            "schedule",
            schedule_string,
        ),
        th.Property(
            "schedule_overrides",
            schedule_overrides_string,
        ),
        th.Property(
            "categories",
            th.ArrayType(
                th.ObjectType(
                    th.Property("id", th.StringType),
                    th.Property("name", th.StringType),
                    th.Property("description", th.StringType),
                    th.Property("active", th.BooleanType),
                    th.Property("sort_order", th.IntegerType),
                )
            ),
        ),
        th.Property("created_at", th.DateTimeType),
    ).to_dict()

    def get_child_context(self, record: dict, context: Optional[dict] = None) -> dict:
        """Get child context from the API."""
        return {"menu_id": record["id"], "location_id": context["location_id"]}


class MenuItemsStream(SpotOnStream):
    """Define menu items stream."""

    name = "menu_items"
    path = "menu/v1/locations/{location_id}/menus/{menu_id}/items"
    primary_keys = ["id", "menu_id", "location_id"]
    parent_stream_type = MenusStream
    records_jsonpath = "$.items[*]"

    schema = th.PropertiesList(
        th.Property("id", th.StringType),
        th.Property("location_id", th.StringType),
        th.Property("menu_id", th.StringType),
        th.Property("name", th.StringType),
        th.Property("description", th.StringType),
        th.Property("active", th.BooleanType),
        th.Property("is_available", th.BooleanType),
        th.Property("image_url", th.StringType),
        th.Property(
            "price",
            prices,
        ),
        th.Property("is_alcohol", th.BooleanType),
        th.Property("sort_order", th.IntegerType),
        # schedule can be null
        th.Property(
            "schedule",
            schedule_string,
        ),
        th.Property(
            "category_references",
            th.ArrayType(th.ObjectType(
                th.Property("category_id", th.StringType),
                th.Property("sort_order", th.IntegerType),
                th.Property("price", prices),
                th.Property("schedule", schedule_string),
                th.Property("schedule_overrides", schedule_overrides_string),
            )),
        ),
        th.Property(
            "category_ids",
            th.ArrayType(th.StringType),
        ),
        th.Property(
            "taxes",
            th.ArrayType(
                th.ObjectType(
                    th.Property("id", th.StringType),
                    th.Property("name", th.StringType),
                    th.Property("percent_rate", th.IntegerType),
                    th.Property("include_in_price", th.BooleanType),
                )
            ),
        ),
        th.Property(
            "modifier_groups",
            th.ArrayType(th.CustomType({"type": ["object", "string"]})),
        ),
        th.Property(
            "item_groups",
            th.ArrayType(th.CustomType({"type": ["object", "string"]})),
        ),
        th.Property("created_at", th.DateTimeType),
        th.Property("thumbnail_url", th.StringType),
    ).to_dict()


class PaidInOutsStream(SpotOnStream):
    """
    Paid-ins and paid-outs for a location (full table by fiscal date).

    Cash added (paid-in) to or removed (paid-out) from the register that is not a sale or refund.

    A paid-in is money put into the drawer for non-sale reasons (e.g. starting change, a catering deposit). 
    A paid-out is money taken out (e.g. petty cash, paying a vendor). 
    
    SpotOn also records cash deposits (drops to a safe). 
    Staff pick a reason and optional comment when they do this on the POS.
    """

    name = "paid_in_outs"
    path = "reporting/v1/locations/{location_id}/paid-in-outs"
    primary_keys = ["id"]
    parent_stream_type = LocationsStream
    records_jsonpath = "$.paid_in_outs[*]"

    schema = th.PropertiesList(
        th.Property("id", th.StringType),
        th.Property("location_id", th.StringType),
        th.Property("pos_system", th.StringType),
        th.Property("activity_type", th.StringType),
        th.Property("tender_type", th.StringType),
        th.Property("amount", th.NumberType),
        th.Property("currency_code", th.StringType),
        th.Property("occurred_at", th.DateTimeType),
        th.Property("business_date", th.DateType),
        th.Property("reason", th.StringType),
        th.Property("comment", th.StringType),
        th.Property("drawer_id", th.StringType),
        th.Property("drawer_session_id", th.StringType),
        th.Property("terminal_id", th.StringType),
        th.Property("employee_id", th.StringType),
        th.Property("status", th.StringType),
        th.Property("last_updated_at", th.DateTimeType),
    ).to_dict()

    def get_url_params(
        self, context: Optional[dict], next_page_token: Optional[Any]
    ) -> Dict[str, Any]:
        params = super().get_url_params(context, next_page_token)
        start_date = self.config.get("start_date", "2000-01-01")
        if isinstance(start_date, str):
            params["fiscal_date_from"] = start_date[:10]
        params["fiscal_date_to"] = date.today().isoformat()
        return params


class TillsStream(SpotOnStream):
    """
    Closed cash drawer sessions for a location.

    A till is one cash-drawer shift: open the drawer, take cash all day, close it.

    When a cashier closes out, SpotOn records what cash should be in the drawer
    versus what was counted. Each closed session is one till. Open drawers are
    not included. Express POS only — Restaurant POS (RPOS) locations do not
    support tills. 
    """

    name = "tills"
    path = "reporting/v1/locations/{location_id}/tills"
    primary_keys = ["drawer_session_id"]
    replication_key = "last_updated_at"
    parent_stream_type = LocationsStream
    records_jsonpath = "$.tills[*]"

    schema = th.PropertiesList(
        th.Property("drawer_session_id", th.StringType),
        th.Property("location_id", th.StringType),
        th.Property("terminal_id", th.StringType),
        th.Property("business_date", th.DateType),
        th.Property("opened_at", th.DateTimeType),
        th.Property("closed_at", th.DateTimeType),
        th.Property("opened_by_employee_id", th.StringType),
        th.Property("closed_by_employee_id", th.StringType),
        th.Property("closed_by_manager_id", th.StringType),
        th.Property("expected_cash_amount", th.NumberType),
        th.Property("actual_cash_amount", th.NumberType),
        th.Property("is_counted", th.BooleanType),
        th.Property("last_updated_at", th.DateTimeType),
    ).to_dict()

    def validate_response(self, response: requests.Response) -> None:
        if response.status_code == 400 and "tills are not supported" in response.text:
            # avoid to fail the whole sync when tills is not supported
            response.status_code = 200
            response._content = b'{"tills":[],"pagination":{"total_pages":0}}'
            return
        super().validate_response(response)


class VirtualTerminalTransactionsStream(SpotOnStream):
    """
    Virtual terminal transaction events for a location.

    Card charges taken through SpotOn's virtual terminal (keyed-in payments).

    Used when there is no physical card reader — staff enter card details on a
    screen (phone orders, invoices, remote payments). Each record is an event
    such as a sale, void, or refund, with amounts and card brand.
    """

    name = "virtual_terminal_transactions"
    path = "reporting/v1/locations/{location_id}/virtual-terminal-transactions"
    primary_keys = ["event_id"]
    parent_stream_type = LocationsStream
    records_jsonpath = "$.transactions[*]"

    schema = th.PropertiesList(
        th.Property("location_id", th.StringType),
        th.Property("transaction_id", th.StringType),
        th.Property("event_id", th.StringType),
        th.Property("parent_transaction_id", th.StringType),
        th.Property("ledger_id", th.StringType),
        th.Property("event_type", th.StringType),
        th.Property("business_date", th.DateType),
        th.Property("merchant_timezone", th.StringType),
        th.Property("occurred_at", th.DateTimeType),
        th.Property("tender", th.StringType),
        th.Property("card_brand", th.StringType),
        th.Property("card_last_4_digits", th.StringType),
        th.Property("is_void", th.BooleanType),
        th.Property("is_refund", th.BooleanType),
        th.Property("sale_amount", th.NumberType),
        th.Property("tip_amount", th.NumberType),
        th.Property("tax_amount", th.NumberType),
        th.Property("surcharge_amount", th.NumberType),
        th.Property("discount_amount", th.NumberType),
        th.Property("shipping_amount", th.NumberType),
        th.Property("convenience_fee_amount", th.NumberType),
        th.Property("total_charged_amount", th.NumberType),
        th.Property("cash_discount_amount", th.NumberType),
        th.Property("gift_card_sale_amount", th.NumberType),
    ).to_dict()

    def get_url_params(
        self, context: Optional[dict], next_page_token: Optional[Any]
    ) -> Dict[str, Any]:
        params = super().get_url_params(context, next_page_token)
        start_date = self.config.get("start_date", "2000-01-01")
        if isinstance(start_date, str):
            params["fiscal_date_from"] = start_date[:10]
        params["fiscal_date_to"] = date.today().isoformat()
        return params


