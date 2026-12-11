from __future__ import annotations

from typing import cast

from typing_extensions import Unpack

from .._http import AsyncHttp, Request, RequestOptions, SyncHttp, path_id
from .._resource import AsyncResource, SyncResource, no_retry_by_default, opts, require, split_account
from ..types import (
    DisabledRoutingPolicy,
    ListRoutingPlansParams,
    ListRoutingPolicyVersionsParams,
    Page,
    RetrieveRoutingPlanParams,
    RoutingPlan,
    RoutingPolicy,
    RoutingPolicyScopeParams,
    RoutingPolicyVersion,
    RoutingSimulation,
    SavedRoutingPolicy,
    SaveRoutingPolicyParams,
    SimulateRoutingPolicyParams,
)

_POLICY = "/v1/routing-policy"


def _plans_list(params: ListRoutingPlansParams, options: RequestOptions | None) -> Request:
    return Request("GET", "/v1/routing-plans", query=params, options=opts(options))


def _plans_retrieve(plan_id: str, params: RetrieveRoutingPlanParams, options: RequestOptions | None) -> Request:
    path = f"/v1/routing-plans/{path_id(plan_id, 'routing_plan_id')}"
    return Request("GET", path, query=params, options=opts(options))


def _versions_list(params: ListRoutingPolicyVersionsParams, options: RequestOptions | None) -> Request:
    return Request("GET", f"{_POLICY}/versions", query=params, options=opts(options))


def _versions_retrieve(version_id: str, params: RoutingPolicyScopeParams, options: RequestOptions | None) -> Request:
    path = f"{_POLICY}/versions/{path_id(version_id, 'version_id')}"
    return Request("GET", path, query=params, options=opts(options))


def _save(params: SaveRoutingPolicyParams, options: RequestOptions | None) -> Request:
    require(params, "routing_policy.save params", "rules")
    query, body = split_account(params)
    return Request("PUT", _POLICY, query=query, body=body, options=no_retry_by_default(options))


def _simulate(params: SimulateRoutingPolicyParams, options: RequestOptions | None) -> Request:
    require(params, "routing_policy.simulate params", "sample")
    query, body = split_account(params)
    return Request("POST", f"{_POLICY}/simulate", query=query, body=body, options=opts(options))


class RoutingPlans(SyncResource):
    """Routing decisions of payments. ``include_charges`` and ``include_payment`` expand each plan."""

    def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListRoutingPlansParams]
    ) -> Page[RoutingPlan]:
        return cast("Page[RoutingPlan]", self._http.page(_plans_list(params, options)))

    def retrieve(
        self,
        routing_plan_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[RetrieveRoutingPlanParams],
    ) -> RoutingPlan:
        return cast(RoutingPlan, self._http.data(_plans_retrieve(routing_plan_id, params, options)))


class AsyncRoutingPlans(AsyncResource):
    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListRoutingPlansParams]
    ) -> Page[RoutingPlan]:
        return cast("Page[RoutingPlan]", await self._http.page(_plans_list(params, options)))

    async def retrieve(
        self,
        routing_plan_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[RetrieveRoutingPlanParams],
    ) -> RoutingPlan:
        return cast(RoutingPlan, await self._http.data(_plans_retrieve(routing_plan_id, params, options)))


class RoutingPolicyVersions(SyncResource):
    """Version history of the routing policy, newest first."""

    def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListRoutingPolicyVersionsParams]
    ) -> Page[RoutingPolicyVersion]:
        return cast("Page[RoutingPolicyVersion]", self._http.page(_versions_list(params, options)))

    def retrieve(
        self, version_id: str, *, options: RequestOptions | None = None, **params: Unpack[RoutingPolicyScopeParams]
    ) -> RoutingPolicy:
        """One version with its rules, active or archived."""
        return cast(RoutingPolicy, self._http.data(_versions_retrieve(version_id, params, options)))


class AsyncRoutingPolicyVersions(AsyncResource):
    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListRoutingPolicyVersionsParams]
    ) -> Page[RoutingPolicyVersion]:
        return cast("Page[RoutingPolicyVersion]", await self._http.page(_versions_list(params, options)))

    async def retrieve(
        self, version_id: str, *, options: RequestOptions | None = None, **params: Unpack[RoutingPolicyScopeParams]
    ) -> RoutingPolicy:
        return cast(RoutingPolicy, await self._http.data(_versions_retrieve(version_id, params, options)))


class RoutingPolicyResource(SyncResource):
    """The account routing policy: ordered rules that pick and order provider configs for a payment. Without an
    active policy the account runs on autopilot (cost order)."""

    def __init__(self, http: SyncHttp) -> None:
        super().__init__(http)
        self.versions = RoutingPolicyVersions(http)

    def retrieve(
        self, *, options: RequestOptions | None = None, **params: Unpack[RoutingPolicyScopeParams]
    ) -> RoutingPolicy | None:
        """The active policy, or ``None`` on autopilot."""
        return cast(
            "RoutingPolicy | None", self._http.data(Request("GET", _POLICY, query=params, options=opts(options)))
        )

    def save(
        self, *, options: RequestOptions | None = None, **params: Unpack[SaveRoutingPolicyParams]
    ) -> SavedRoutingPolicy:
        """Writes the full rule list as a new version and activates it. Rule errors answer 422 with
        ``details["errors"]``. Every call writes a version, so this ``PUT`` is sent once unless you pass
        ``max_retries``."""
        return cast(SavedRoutingPolicy, self._http.data(_save(params, options)))

    def disable(
        self, *, options: RequestOptions | None = None, **params: Unpack[RoutingPolicyScopeParams]
    ) -> DisabledRoutingPolicy:
        """Archives the active policy: payments go back to autopilot."""
        req = Request("DELETE", _POLICY, query=params, options=opts(options))
        return cast(DisabledRoutingPolicy, self._http.data(req))

    def simulate(
        self, *, options: RequestOptions | None = None, **params: Unpack[SimulateRoutingPolicyParams]
    ) -> RoutingSimulation:
        """Runs the resolver on a sample payment with the candidate ``rules``, or the active policy. Writes nothing."""
        return cast(RoutingSimulation, self._http.data(_simulate(params, options)))


class AsyncRoutingPolicyResource(AsyncResource):
    def __init__(self, http: AsyncHttp) -> None:
        super().__init__(http)
        self.versions = AsyncRoutingPolicyVersions(http)

    async def retrieve(
        self, *, options: RequestOptions | None = None, **params: Unpack[RoutingPolicyScopeParams]
    ) -> RoutingPolicy | None:
        req = Request("GET", _POLICY, query=params, options=opts(options))
        return cast("RoutingPolicy | None", await self._http.data(req))

    async def save(
        self, *, options: RequestOptions | None = None, **params: Unpack[SaveRoutingPolicyParams]
    ) -> SavedRoutingPolicy:
        return cast(SavedRoutingPolicy, await self._http.data(_save(params, options)))

    async def disable(
        self, *, options: RequestOptions | None = None, **params: Unpack[RoutingPolicyScopeParams]
    ) -> DisabledRoutingPolicy:
        req = Request("DELETE", _POLICY, query=params, options=opts(options))
        return cast(DisabledRoutingPolicy, await self._http.data(req))

    async def simulate(
        self, *, options: RequestOptions | None = None, **params: Unpack[SimulateRoutingPolicyParams]
    ) -> RoutingSimulation:
        return cast(RoutingSimulation, await self._http.data(_simulate(params, options)))
