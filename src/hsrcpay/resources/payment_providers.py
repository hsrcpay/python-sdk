from __future__ import annotations

from collections.abc import Mapping
from typing import Any, cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, opts
from ..types import ListPaymentProvidersParams, Page, PaymentProvider, PaymentProviderCatalogParams


def _catalog_query(params: Mapping[str, Any], label: str) -> dict[str, Any]:
    if "account_id" in params and "sandbox_mode" in params:
        raise HsrcpayValidationError(label, ["sandbox_mode: send either account_id or sandbox_mode, not both"])
    query = dict(params)
    if "sandbox_mode" in query:
        # ``False`` means production only, so it is sent as a string: a boolean ``False`` is left out of the query.
        query["sandbox_mode"] = "true" if query["sandbox_mode"] else "false"
    return query


def _list(params: ListPaymentProvidersParams, options: RequestOptions | None) -> Request:
    query = _catalog_query(params, "payment_providers.list params")
    return Request("GET", "/v1/payment-providers", query=query, options=opts(options))


def _retrieve(identifier: str, params: PaymentProviderCatalogParams, options: RequestOptions | None) -> Request:
    query = _catalog_query(params, "payment_providers.retrieve params")
    path = f"/v1/payment-providers/{path_id(identifier, 'identifier')}"
    return Request("GET", path, query=query, options=opts(options))


class PaymentProviders(SyncResource):
    """The read-only provider catalog. Connect a provider with ``payment_provider_configs.create``."""

    def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListPaymentProvidersParams]
    ) -> Page[PaymentProvider]:
        return cast("Page[PaymentProvider]", self._http.page(_list(params, options)))

    def retrieve(
        self, identifier: str, *, options: RequestOptions | None = None, **params: Unpack[PaymentProviderCatalogParams]
    ) -> PaymentProvider:
        """One provider by its identifier, for example ``stripe``."""
        return cast(PaymentProvider, self._http.data(_retrieve(identifier, params, options)))


class AsyncPaymentProviders(AsyncResource):
    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListPaymentProvidersParams]
    ) -> Page[PaymentProvider]:
        return cast("Page[PaymentProvider]", await self._http.page(_list(params, options)))

    async def retrieve(
        self, identifier: str, *, options: RequestOptions | None = None, **params: Unpack[PaymentProviderCatalogParams]
    ) -> PaymentProvider:
        return cast(PaymentProvider, await self._http.data(_retrieve(identifier, params, options)))
