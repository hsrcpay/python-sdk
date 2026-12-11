from __future__ import annotations

import builtins
from typing import Any, cast

from typing_extensions import Unpack

from .._errors import HsrcpayValidationError
from .._http import AsyncHttp, Request, RequestOptions, SyncHttp, path_id
from .._resource import AsyncResource, SyncResource, opts, require, split_account, wire_query
from ..types import (
    MAX_LOOKUP_KEYS,
    CreatePriceParams,
    CreateProductParams,
    ListPricesParams,
    ListProductPricesParams,
    ListProductsParams,
    Page,
    Price,
    PriceStatus,
    Product,
    ProductFeature,
    ProductFeatureScopeParams,
    ProductStatus,
    ProductUsage,
    RemoveProductFeatureParams,
    SetProductFeatureParams,
    UpdatePriceParams,
    UpdateProductParams,
)

_STATUSES = ("active", "inactive", "archived")


def _product(product_id: str) -> str:
    return f"/v1/products/{path_id(product_id, 'product_id')}"


def _price(product_id: str, price_id: str) -> str:
    return f"{_product(product_id)}/prices/{path_id(price_id, 'price_id')}"


def _feature(product_id: str, feature_id: str) -> str:
    return f"{_product(product_id)}/features/{path_id(feature_id, 'feature_id')}"


def _status_body(status: str, label: str) -> dict[str, Any]:
    if status not in _STATUSES:
        raise HsrcpayValidationError(label, [f"status: must be one of {', '.join(_STATUSES)}"])
    return {"status": status}


def _create(params: CreateProductParams, options: RequestOptions | None) -> Request:
    require(params, "products.create params", "name")
    return Request("POST", "/v1/products", body=dict(params), options=opts(options))


def _create_price(product_id: str, params: CreatePriceParams, options: RequestOptions | None) -> Request:
    require(params, "products.prices.create params", "type", "currency")
    return Request("POST", f"{_product(product_id)}/prices", body=dict(params), options=opts(options))


def _list_prices(params: ListPricesParams, options: RequestOptions | None) -> Request:
    keys = params.get("lookup_keys")
    if keys is not None and not 1 <= len(keys) <= MAX_LOOKUP_KEYS:
        raise HsrcpayValidationError("prices.list params", [f"lookup_keys: 1 to {MAX_LOOKUP_KEYS} keys"])
    return Request("GET", "/v1/prices", query=wire_query(params, lists=("lookup_keys",)), options=opts(options))


def _set_feature(
    product_id: str, feature_id: str, params: SetProductFeatureParams, options: RequestOptions | None
) -> Request:
    require(params, "products.features.set params", "value")
    query, body = split_account(params)
    return Request("PUT", _feature(product_id, feature_id), query=query, body=body, options=opts(options))


class ProductPrices(SyncResource):
    """Prices of one product."""

    def list(
        self, product_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListProductPricesParams]
    ) -> Page[Price]:
        req = Request("GET", f"{_product(product_id)}/prices", query=params, options=opts(options))
        return cast("Page[Price]", self._http.page(req))

    def create(
        self, product_id: str, *, options: RequestOptions | None = None, **params: Unpack[CreatePriceParams]
    ) -> Price:
        return cast(Price, self._http.data(_create_price(product_id, params, options)))

    def retrieve(self, product_id: str, price_id: str, *, options: RequestOptions | None = None) -> Price:
        return cast(Price, self._http.data(Request("GET", _price(product_id, price_id), options=opts(options))))

    def update(
        self,
        product_id: str,
        price_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[UpdatePriceParams],
    ) -> Price:
        """Amounts, currency and interval are fixed once a price exists: create a new price instead."""
        req = Request("PUT", _price(product_id, price_id), body=dict(params), options=opts(options))
        return cast(Price, self._http.data(req))

    def update_status(
        self, product_id: str, price_id: str, status: PriceStatus, *, options: RequestOptions | None = None
    ) -> Price:
        body = _status_body(status, "products.prices.update_status status")
        req = Request("POST", f"{_price(product_id, price_id)}/status", body=body, options=opts(options))
        return cast(Price, self._http.data(req))


class AsyncProductPrices(AsyncResource):
    async def list(
        self, product_id: str, *, options: RequestOptions | None = None, **params: Unpack[ListProductPricesParams]
    ) -> Page[Price]:
        req = Request("GET", f"{_product(product_id)}/prices", query=params, options=opts(options))
        return cast("Page[Price]", await self._http.page(req))

    async def create(
        self, product_id: str, *, options: RequestOptions | None = None, **params: Unpack[CreatePriceParams]
    ) -> Price:
        return cast(Price, await self._http.data(_create_price(product_id, params, options)))

    async def retrieve(self, product_id: str, price_id: str, *, options: RequestOptions | None = None) -> Price:
        req = Request("GET", _price(product_id, price_id), options=opts(options))
        return cast(Price, await self._http.data(req))

    async def update(
        self,
        product_id: str,
        price_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[UpdatePriceParams],
    ) -> Price:
        req = Request("PUT", _price(product_id, price_id), body=dict(params), options=opts(options))
        return cast(Price, await self._http.data(req))

    async def update_status(
        self, product_id: str, price_id: str, status: PriceStatus, *, options: RequestOptions | None = None
    ) -> Price:
        body = _status_body(status, "products.prices.update_status status")
        req = Request("POST", f"{_price(product_id, price_id)}/status", body=body, options=opts(options))
        return cast(Price, await self._http.data(req))


class ProductFeatures(SyncResource):
    """The entitlement values a product (or one of its prices) gives."""

    def list(
        self, product_id: str, *, options: RequestOptions | None = None, **params: Unpack[ProductFeatureScopeParams]
    ) -> builtins.list[ProductFeature]:
        req = Request("GET", f"{_product(product_id)}/features", query=params, options=opts(options))
        return cast("builtins.list[ProductFeature]", self._http.data(req))

    def set(
        self,
        product_id: str,
        feature_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[SetProductFeatureParams],
    ) -> ProductFeature:
        return cast(ProductFeature, self._http.data(_set_feature(product_id, feature_id, params, options)))

    def remove(
        self,
        product_id: str,
        feature_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[RemoveProductFeatureParams],
    ) -> None:
        self._http.data(Request("DELETE", _feature(product_id, feature_id), query=params, options=opts(options)))


class AsyncProductFeatures(AsyncResource):
    async def list(
        self, product_id: str, *, options: RequestOptions | None = None, **params: Unpack[ProductFeatureScopeParams]
    ) -> builtins.list[ProductFeature]:
        req = Request("GET", f"{_product(product_id)}/features", query=params, options=opts(options))
        return cast("builtins.list[ProductFeature]", await self._http.data(req))

    async def set(
        self,
        product_id: str,
        feature_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[SetProductFeatureParams],
    ) -> ProductFeature:
        return cast(ProductFeature, await self._http.data(_set_feature(product_id, feature_id, params, options)))

    async def remove(
        self,
        product_id: str,
        feature_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[RemoveProductFeatureParams],
    ) -> None:
        req = Request("DELETE", _feature(product_id, feature_id), query=params, options=opts(options))
        await self._http.data(req)


class Products(SyncResource):
    def __init__(self, http: SyncHttp) -> None:
        super().__init__(http)
        self.prices = ProductPrices(http)
        self.features = ProductFeatures(http)

    def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreateProductParams]) -> Product:
        """``default_price_data`` creates the default price in the same call."""
        return cast(Product, self._http.data(_create(params, options)))

    def retrieve(self, product_id: str, *, options: RequestOptions | None = None) -> Product:
        return cast(Product, self._http.data(Request("GET", _product(product_id), options=opts(options))))

    def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListProductsParams]) -> Page[Product]:
        req = Request("GET", "/v1/products", query=params, options=opts(options))
        return cast("Page[Product]", self._http.page(req))

    def update(
        self, product_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateProductParams]
    ) -> Product:
        req = Request("PUT", _product(product_id), body=dict(params), options=opts(options))
        return cast(Product, self._http.data(req))

    def update_status(
        self, product_id: str, status: ProductStatus, *, options: RequestOptions | None = None
    ) -> Product:
        body = _status_body(status, "products.update_status status")
        req = Request("POST", f"{_product(product_id)}/status", body=body, options=opts(options))
        return cast(Product, self._http.data(req))

    def usage(self, product_id: str, *, options: RequestOptions | None = None) -> ProductUsage:
        """How often the product is referenced; ``deletable`` says whether ``delete`` can succeed."""
        req = Request("GET", f"{_product(product_id)}/usage", options=opts(options))
        return cast(ProductUsage, self._http.data(req))

    def delete(self, product_id: str, *, options: RequestOptions | None = None) -> dict[str, Any]:
        """Deletes a product nothing points to (see ``usage``). Archive it with ``update_status`` otherwise."""
        req = Request("DELETE", _product(product_id), options=opts(options))
        return cast("dict[str, Any]", self._http.data(req))


class AsyncProducts(AsyncResource):
    def __init__(self, http: AsyncHttp) -> None:
        super().__init__(http)
        self.prices = AsyncProductPrices(http)
        self.features = AsyncProductFeatures(http)

    async def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreateProductParams]) -> Product:
        return cast(Product, await self._http.data(_create(params, options)))

    async def retrieve(self, product_id: str, *, options: RequestOptions | None = None) -> Product:
        return cast(Product, await self._http.data(Request("GET", _product(product_id), options=opts(options))))

    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListProductsParams]
    ) -> Page[Product]:
        req = Request("GET", "/v1/products", query=params, options=opts(options))
        return cast("Page[Product]", await self._http.page(req))

    async def update(
        self, product_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateProductParams]
    ) -> Product:
        req = Request("PUT", _product(product_id), body=dict(params), options=opts(options))
        return cast(Product, await self._http.data(req))

    async def update_status(
        self, product_id: str, status: ProductStatus, *, options: RequestOptions | None = None
    ) -> Product:
        body = _status_body(status, "products.update_status status")
        req = Request("POST", f"{_product(product_id)}/status", body=body, options=opts(options))
        return cast(Product, await self._http.data(req))

    async def usage(self, product_id: str, *, options: RequestOptions | None = None) -> ProductUsage:
        req = Request("GET", f"{_product(product_id)}/usage", options=opts(options))
        return cast(ProductUsage, await self._http.data(req))

    async def delete(self, product_id: str, *, options: RequestOptions | None = None) -> dict[str, Any]:
        req = Request("DELETE", _product(product_id), options=opts(options))
        return cast("dict[str, Any]", await self._http.data(req))


class Prices(SyncResource):
    """Account-wide price list. Create and change prices under ``products.prices``."""

    def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListPricesParams]) -> Page[Price]:
        return cast("Page[Price]", self._http.page(_list_prices(params, options)))

    def retrieve(self, price_id: str, *, options: RequestOptions | None = None) -> Price:
        req = Request("GET", f"/v1/prices/{path_id(price_id, 'price_id')}", options=opts(options))
        return cast(Price, self._http.data(req))


class AsyncPrices(AsyncResource):
    async def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListPricesParams]) -> Page[Price]:
        return cast("Page[Price]", await self._http.page(_list_prices(params, options)))

    async def retrieve(self, price_id: str, *, options: RequestOptions | None = None) -> Price:
        req = Request("GET", f"/v1/prices/{path_id(price_id, 'price_id')}", options=opts(options))
        return cast(Price, await self._http.data(req))
