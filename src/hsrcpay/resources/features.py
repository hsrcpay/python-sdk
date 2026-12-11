from __future__ import annotations

from typing import cast

from typing_extensions import Unpack

from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, opts, require, split_account
from ..types import CreateFeatureParams, Feature, FeatureScopeParams, ListFeaturesParams, Page, UpdateFeatureParams


def _path(feature_id: str) -> str:
    return f"/v1/features/{path_id(feature_id, 'feature_id')}"


def _create(params: CreateFeatureParams, options: RequestOptions | None) -> Request:
    require(params, "features.create params", "lookup_key", "name", "type")
    query, body = split_account(params)
    return Request("POST", "/v1/features", query=query, body=body, options=opts(options))


def _update(feature_id: str, params: UpdateFeatureParams, options: RequestOptions | None) -> Request:
    query, body = split_account(params)
    return Request("PATCH", _path(feature_id), query=query, body=body, options=opts(options))


class Features(SyncResource):
    """Entitlement features: what a product or a grant can give a customer."""

    def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreateFeatureParams]) -> Feature:
        return cast(Feature, self._http.data(_create(params, options)))

    def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListFeaturesParams]) -> Page[Feature]:
        req = Request("GET", "/v1/features", query=params, options=opts(options))
        return cast("Page[Feature]", self._http.page(req))

    def retrieve(
        self, feature_id: str, *, options: RequestOptions | None = None, **params: Unpack[FeatureScopeParams]
    ) -> Feature:
        return cast(Feature, self._http.data(Request("GET", _path(feature_id), query=params, options=opts(options))))

    def update(
        self, feature_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateFeatureParams]
    ) -> Feature:
        return cast(Feature, self._http.data(_update(feature_id, params, options)))

    def archive(
        self, feature_id: str, *, options: RequestOptions | None = None, **params: Unpack[FeatureScopeParams]
    ) -> Feature:
        req = Request("POST", f"{_path(feature_id)}/archive", query=params, options=opts(options))
        return cast(Feature, self._http.data(req))


class AsyncFeatures(AsyncResource):
    async def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreateFeatureParams]) -> Feature:
        return cast(Feature, await self._http.data(_create(params, options)))

    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListFeaturesParams]
    ) -> Page[Feature]:
        req = Request("GET", "/v1/features", query=params, options=opts(options))
        return cast("Page[Feature]", await self._http.page(req))

    async def retrieve(
        self, feature_id: str, *, options: RequestOptions | None = None, **params: Unpack[FeatureScopeParams]
    ) -> Feature:
        req = Request("GET", _path(feature_id), query=params, options=opts(options))
        return cast(Feature, await self._http.data(req))

    async def update(
        self, feature_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateFeatureParams]
    ) -> Feature:
        return cast(Feature, await self._http.data(_update(feature_id, params, options)))

    async def archive(
        self, feature_id: str, *, options: RequestOptions | None = None, **params: Unpack[FeatureScopeParams]
    ) -> Feature:
        req = Request("POST", f"{_path(feature_id)}/archive", query=params, options=opts(options))
        return cast(Feature, await self._http.data(req))
