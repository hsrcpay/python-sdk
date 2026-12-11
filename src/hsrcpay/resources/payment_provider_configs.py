from __future__ import annotations

import builtins
from collections.abc import Mapping
from typing import Any, cast

from typing_extensions import Unpack

from .._http import AsyncHttp, Request, RequestOptions, SyncHttp, path_id
from .._resource import AsyncResource, SyncResource, check_metadata, opts, require, split_account
from ..types import (
    CreateFeeRuleParams,
    CreatePaymentProviderConfigParams,
    FeeRule,
    FeeRuleOptions,
    ListPaymentProviderConfigsParams,
    Page,
    PaymentProviderConfig,
    PaymentProviderConfigRouting,
    PaymentProviderConfigRoutingParams,
    UpdateFeeRuleParams,
    UpdatePaymentProviderConfigParams,
)


def _path(config_id: str) -> str:
    return f"/v1/payment-provider-configs/{path_id(config_id, 'config_id')}"


def _rules_path(config_id: str, rule_id: str | None = None) -> str:
    base = f"{_path(config_id)}/fee-rules"
    return base if rule_id is None else f"{base}/{path_id(rule_id, 'rule_id')}"


def _wire_body(params: Mapping[str, Any]) -> dict[str, Any]:
    """``provider_options`` is sent as ``options``: the Python name ``options`` holds the per-call settings."""
    body = dict(params)
    if "provider_options" in body:
        body["options"] = body.pop("provider_options")
    return body


def _create(params: CreatePaymentProviderConfigParams, options: RequestOptions | None) -> Request:
    label = "payment_provider_configs.create params"
    require(params, label, "account_id", "provider_identifier", "credentials", "allowed_capabilities")
    check_metadata(params, label)
    query, body = split_account(_wire_body(params))
    return Request("POST", "/v1/payment-provider-configs", query=query, body=body, options=opts(options))


def _update(config_id: str, params: UpdatePaymentProviderConfigParams, options: RequestOptions | None) -> Request:
    check_metadata(params, "payment_provider_configs.update params")
    return Request("PUT", _path(config_id), body=_wire_body(params), options=opts(options))


def _create_rule(config_id: str, params: CreateFeeRuleParams, options: RequestOptions | None) -> Request:
    require(params, "payment_provider_configs.fee_rules.create params", "percent_bps", "fixed_minor", "fixed_currency")
    return Request("POST", _rules_path(config_id), body=dict(params), options=opts(options))


class FeeRules(SyncResource):
    """Fee rules of one config. Writes are live mode only: sandbox keys get 403."""

    def list(self, config_id: str, *, options: RequestOptions | None = None) -> builtins.list[FeeRule]:
        """Every rule of the config, not paginated."""
        req = Request("GET", _rules_path(config_id), options=opts(options))
        return cast("builtins.list[FeeRule]", self._http.data(req))

    def create(
        self, config_id: str, *, options: RequestOptions | None = None, **params: Unpack[CreateFeeRuleParams]
    ) -> FeeRule:
        return cast(FeeRule, self._http.data(_create_rule(config_id, params, options)))

    def update(
        self,
        config_id: str,
        rule_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[UpdateFeeRuleParams],
    ) -> FeeRule:
        """``PUT``, but every field is optional: fields left out keep their value."""
        req = Request("PUT", _rules_path(config_id, rule_id), body=dict(params), options=opts(options))
        return cast(FeeRule, self._http.data(req))

    def delete(self, config_id: str, rule_id: str, *, options: RequestOptions | None = None) -> bool:
        req = Request("DELETE", _rules_path(config_id, rule_id), options=opts(options))
        return cast(bool, self._http.data(req))

    def options(self, config_id: str, *, options: RequestOptions | None = None) -> FeeRuleOptions:
        """What a rule of this config can match: methods, card origins, currencies and the percent range."""
        req = Request("GET", f"{_rules_path(config_id)}/options", options=opts(options))
        return cast(FeeRuleOptions, self._http.data(req))


class AsyncFeeRules(AsyncResource):
    async def list(self, config_id: str, *, options: RequestOptions | None = None) -> builtins.list[FeeRule]:
        req = Request("GET", _rules_path(config_id), options=opts(options))
        return cast("builtins.list[FeeRule]", await self._http.data(req))

    async def create(
        self, config_id: str, *, options: RequestOptions | None = None, **params: Unpack[CreateFeeRuleParams]
    ) -> FeeRule:
        return cast(FeeRule, await self._http.data(_create_rule(config_id, params, options)))

    async def update(
        self,
        config_id: str,
        rule_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[UpdateFeeRuleParams],
    ) -> FeeRule:
        req = Request("PUT", _rules_path(config_id, rule_id), body=dict(params), options=opts(options))
        return cast(FeeRule, await self._http.data(req))

    async def delete(self, config_id: str, rule_id: str, *, options: RequestOptions | None = None) -> bool:
        req = Request("DELETE", _rules_path(config_id, rule_id), options=opts(options))
        return cast(bool, await self._http.data(req))

    async def options(self, config_id: str, *, options: RequestOptions | None = None) -> FeeRuleOptions:
        req = Request("GET", f"{_rules_path(config_id)}/options", options=opts(options))
        return cast(FeeRuleOptions, await self._http.data(req))


class PaymentProviderConfigs(SyncResource):
    """The account's connections to payment providers. Sandbox keys can read configs; writes answer 403."""

    def __init__(self, http: SyncHttp) -> None:
        super().__init__(http)
        self.fee_rules = FeeRules(http)

    def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListPaymentProviderConfigsParams]
    ) -> Page[PaymentProviderConfig]:
        req = Request("GET", "/v1/payment-provider-configs", query=params, options=opts(options))
        return cast("Page[PaymentProviderConfig]", self._http.page(req))

    def create(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreatePaymentProviderConfigParams]
    ) -> PaymentProviderConfig:
        """``account_id`` is required here and goes in the query."""
        return cast(PaymentProviderConfig, self._http.data(_create(params, options)))

    def retrieve(self, config_id: str, *, options: RequestOptions | None = None) -> PaymentProviderConfig:
        """With its ``fee_rules``."""
        return cast(PaymentProviderConfig, self._http.data(Request("GET", _path(config_id), options=opts(options))))

    def update(
        self,
        config_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[UpdatePaymentProviderConfigParams],
    ) -> PaymentProviderConfig:
        """``PUT``, but every field is optional: fields left out keep their value."""
        req = _update(config_id, params, options)
        return cast(PaymentProviderConfig, self._http.data(req))

    def delete(self, config_id: str, *, options: RequestOptions | None = None) -> bool:
        """Soft delete; charges keep pointing to the config."""
        return cast(bool, self._http.data(Request("DELETE", _path(config_id), options=opts(options))))

    def routing(
        self,
        config_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[PaymentProviderConfigRoutingParams],
    ) -> PaymentProviderConfigRouting:
        """The rules of the active routing policy that list the config."""
        req = Request("GET", f"{_path(config_id)}/routing", query=params, options=opts(options))
        return cast(PaymentProviderConfigRouting, self._http.data(req))


class AsyncPaymentProviderConfigs(AsyncResource):
    def __init__(self, http: AsyncHttp) -> None:
        super().__init__(http)
        self.fee_rules = AsyncFeeRules(http)

    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListPaymentProviderConfigsParams]
    ) -> Page[PaymentProviderConfig]:
        req = Request("GET", "/v1/payment-provider-configs", query=params, options=opts(options))
        return cast("Page[PaymentProviderConfig]", await self._http.page(req))

    async def create(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreatePaymentProviderConfigParams]
    ) -> PaymentProviderConfig:
        return cast(PaymentProviderConfig, await self._http.data(_create(params, options)))

    async def retrieve(self, config_id: str, *, options: RequestOptions | None = None) -> PaymentProviderConfig:
        req = Request("GET", _path(config_id), options=opts(options))
        return cast(PaymentProviderConfig, await self._http.data(req))

    async def update(
        self,
        config_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[UpdatePaymentProviderConfigParams],
    ) -> PaymentProviderConfig:
        req = _update(config_id, params, options)
        return cast(PaymentProviderConfig, await self._http.data(req))

    async def delete(self, config_id: str, *, options: RequestOptions | None = None) -> bool:
        return cast(bool, await self._http.data(Request("DELETE", _path(config_id), options=opts(options))))

    async def routing(
        self,
        config_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[PaymentProviderConfigRoutingParams],
    ) -> PaymentProviderConfigRouting:
        req = Request("GET", f"{_path(config_id)}/routing", query=params, options=opts(options))
        return cast(PaymentProviderConfigRouting, await self._http.data(req))
