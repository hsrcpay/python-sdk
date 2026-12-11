from __future__ import annotations

from typing import Any, cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import AsyncHttp, Request, RequestOptions, SyncHttp, path_id
from .._resource import AsyncResource, SyncResource, check_metadata, opts, split_account
from ..types import (
    CreateCustomerAddressParams,
    CreateCustomerParams,
    Customer,
    ListCustomersParams,
    Page,
    UpdateCustomerAddressParams,
    UpdateCustomerParams,
)
from .customer_credits import AsyncCustomerCredits, CustomerCredits
from .entitlements import AsyncCustomerEntitlements, CustomerEntitlements


def _create(params: CreateCustomerParams, options: RequestOptions | None) -> Request:
    label = "customers.create params"
    if not isinstance(params.get("name"), str):
        raise HsrcpayValidationError(label, ["name: required"])
    check_metadata(params, label)
    query, body = split_account(params)
    return Request("POST", "/v1/customers", query=query, body=body, options=opts(options))


def _path(customer_id: str) -> str:
    return f"/v1/customers/{path_id(customer_id, 'customer_id')}"


def _address_path(customer_id: str, address_id: str) -> str:
    return f"{_path(customer_id)}/addresses/{path_id(address_id, 'address_id')}"


class CustomerAddresses(SyncResource):
    """Addresses of one customer. The customer id already identifies the account."""

    def create(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[CreateCustomerAddressParams]
    ) -> dict[str, Any]:
        req = Request("POST", f"{_path(customer_id)}/addresses", body=dict(params), options=opts(options))
        return cast("dict[str, Any]", self._http.data(req))

    def update(
        self,
        customer_id: str,
        address_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[UpdateCustomerAddressParams],
    ) -> dict[str, Any]:
        req = Request("PATCH", _address_path(customer_id, address_id), body=dict(params), options=opts(options))
        return cast("dict[str, Any]", self._http.data(req))

    def mark_primary(
        self, customer_id: str, address_id: str, *, options: RequestOptions | None = None
    ) -> dict[str, Any]:
        """Sets the address as the default of its type."""
        req = Request("POST", f"{_address_path(customer_id, address_id)}/mark-primary", body={}, options=opts(options))
        return cast("dict[str, Any]", self._http.data(req))

    def delete(self, customer_id: str, address_id: str, *, options: RequestOptions | None = None) -> None:
        self._http.send(Request("DELETE", _address_path(customer_id, address_id), options=opts(options)))


class Customers(SyncResource):
    def __init__(self, http: SyncHttp) -> None:
        super().__init__(http)
        self.addresses = CustomerAddresses(http)
        self.credits = CustomerCredits(http)
        self.entitlements = CustomerEntitlements(http)

    def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreateCustomerParams]) -> Customer:
        return cast(Customer, self._http.data(_create(params, options)))

    def retrieve(self, customer_id: str, *, options: RequestOptions | None = None) -> Customer:
        return cast(Customer, self._http.data(Request("GET", _path(customer_id), options=opts(options))))

    def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListCustomersParams]) -> Page[Customer]:
        req = Request("GET", "/v1/customers", query=params, options=opts(options))
        return cast("Page[Customer]", self._http.page(req))

    def update(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateCustomerParams]
    ) -> Customer:
        check_metadata(params, "customers.update params")
        req = Request("PATCH", _path(customer_id), body=dict(params), options=opts(options))
        return cast(Customer, self._http.data(req))

    def delete(self, customer_id: str, *, options: RequestOptions | None = None) -> None:
        """Soft delete. Answers 409 with ``error_code == "customer_has_active_subscriptions"`` while the customer
        still has a subscription."""
        self._http.send(Request("DELETE", _path(customer_id), options=opts(options)))


class AsyncCustomerAddresses(AsyncResource):
    async def create(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[CreateCustomerAddressParams]
    ) -> dict[str, Any]:
        req = Request("POST", f"{_path(customer_id)}/addresses", body=dict(params), options=opts(options))
        return cast("dict[str, Any]", await self._http.data(req))

    async def update(
        self,
        customer_id: str,
        address_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[UpdateCustomerAddressParams],
    ) -> dict[str, Any]:
        req = Request("PATCH", _address_path(customer_id, address_id), body=dict(params), options=opts(options))
        return cast("dict[str, Any]", await self._http.data(req))

    async def mark_primary(
        self, customer_id: str, address_id: str, *, options: RequestOptions | None = None
    ) -> dict[str, Any]:
        req = Request("POST", f"{_address_path(customer_id, address_id)}/mark-primary", body={}, options=opts(options))
        return cast("dict[str, Any]", await self._http.data(req))

    async def delete(self, customer_id: str, address_id: str, *, options: RequestOptions | None = None) -> None:
        await self._http.send(Request("DELETE", _address_path(customer_id, address_id), options=opts(options)))


class AsyncCustomers(AsyncResource):
    def __init__(self, http: AsyncHttp) -> None:
        super().__init__(http)
        self.addresses = AsyncCustomerAddresses(http)
        self.credits = AsyncCustomerCredits(http)
        self.entitlements = AsyncCustomerEntitlements(http)

    async def create(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreateCustomerParams]
    ) -> Customer:
        return cast(Customer, await self._http.data(_create(params, options)))

    async def retrieve(self, customer_id: str, *, options: RequestOptions | None = None) -> Customer:
        return cast(Customer, await self._http.data(Request("GET", _path(customer_id), options=opts(options))))

    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListCustomersParams]
    ) -> Page[Customer]:
        req = Request("GET", "/v1/customers", query=params, options=opts(options))
        return cast("Page[Customer]", await self._http.page(req))

    async def update(
        self, customer_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateCustomerParams]
    ) -> Customer:
        check_metadata(params, "customers.update params")
        req = Request("PATCH", _path(customer_id), body=dict(params), options=opts(options))
        return cast(Customer, await self._http.data(req))

    async def delete(self, customer_id: str, *, options: RequestOptions | None = None) -> None:
        await self._http.send(Request("DELETE", _path(customer_id), options=opts(options)))
