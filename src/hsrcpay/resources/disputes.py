from __future__ import annotations

from typing import cast

from typing_extensions import Unpack

from .._http import Request, RequestOptions, path_id
from .._resource import AsyncResource, SyncResource, opts, require, split_account
from ..types import (
    CloseTestDisputeParams,
    CreateTestDisputeParams,
    Dispute,
    DisputeAccountParams,
    ListDisputesParams,
    Page,
    UpdateDisputeParams,
)


def _path(dispute_id: str) -> str:
    return f"/v1/disputes/{path_id(dispute_id, 'dispute_id')}"


def _list(params: ListDisputesParams, options: RequestOptions | None) -> Request:
    return Request("GET", "/v1/disputes", query=params, options=opts(options))


def _retrieve(dispute_id: str, params: DisputeAccountParams, options: RequestOptions | None) -> Request:
    return Request("GET", _path(dispute_id), query=params, options=opts(options))


def _update(dispute_id: str, params: UpdateDisputeParams, options: RequestOptions | None) -> Request:
    query, body = split_account(params)
    return Request("PATCH", _path(dispute_id), query=query, body=body, options=opts(options))


def _accept(dispute_id: str, params: DisputeAccountParams, options: RequestOptions | None) -> Request:
    return Request("POST", f"{_path(dispute_id)}/accept", query=params, body={}, options=opts(options))


def _create_test(params: CreateTestDisputeParams, options: RequestOptions | None) -> Request:
    require(params, "disputes.create_test params", "payment_id")
    query, body = split_account(params)
    return Request("POST", "/v1/disputes", query=query, body=body, options=opts(options))


def _close_test(dispute_id: str, params: CloseTestDisputeParams, options: RequestOptions | None) -> Request:
    require(params, "disputes.close_test params", "outcome")
    query, body = split_account(params)
    return Request("POST", f"{_path(dispute_id)}/close", query=query, body=body, options=opts(options))


class Disputes(SyncResource):
    """Chargebacks opened by cardholders. Refusals carry their code in ``error_code``:
    ``dispute_evidence_window_closed`` and ``dispute_not_awaiting_response`` (409), ``dispute_evidence_missing``
    (400), ``dispute_already_open`` (409) and ``dispute_test_mode_only`` (403)."""

    def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListDisputesParams]) -> Page[Dispute]:
        return cast("Page[Dispute]", self._http.page(_list(params, options)))

    def retrieve(
        self, dispute_id: str, *, options: RequestOptions | None = None, **params: Unpack[DisputeAccountParams]
    ) -> Dispute:
        return cast(Dispute, self._http.data(_retrieve(dispute_id, params, options)))

    def update(
        self, dispute_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateDisputeParams]
    ) -> Dispute:
        """Saves evidence and metadata while the dispute needs a response. Evidence fields merge and an empty string
        clears one. ``submit=True`` sends the evidence to the issuer and locks it."""
        return cast(Dispute, self._http.data(_update(dispute_id, params, options)))

    def accept(
        self, dispute_id: str, *, options: RequestOptions | None = None, **params: Unpack[DisputeAccountParams]
    ) -> Dispute:
        """Concedes without evidence. The dispute closes as ``lost`` and cannot be reopened."""
        return cast(Dispute, self._http.data(_accept(dispute_id, params, options)))

    def create_test(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreateTestDisputeParams]
    ) -> Dispute:
        """Opens a dispute on a captured payment to rehearse the flow. Test keys only."""
        return cast(Dispute, self._http.data(_create_test(params, options)))

    def close_test(
        self, dispute_id: str, *, options: RequestOptions | None = None, **params: Unpack[CloseTestDisputeParams]
    ) -> Dispute:
        """Plays the issuer's decision on an open test dispute. Test keys only."""
        return cast(Dispute, self._http.data(_close_test(dispute_id, params, options)))


class AsyncDisputes(AsyncResource):
    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListDisputesParams]
    ) -> Page[Dispute]:
        return cast("Page[Dispute]", await self._http.page(_list(params, options)))

    async def retrieve(
        self, dispute_id: str, *, options: RequestOptions | None = None, **params: Unpack[DisputeAccountParams]
    ) -> Dispute:
        return cast(Dispute, await self._http.data(_retrieve(dispute_id, params, options)))

    async def update(
        self, dispute_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateDisputeParams]
    ) -> Dispute:
        return cast(Dispute, await self._http.data(_update(dispute_id, params, options)))

    async def accept(
        self, dispute_id: str, *, options: RequestOptions | None = None, **params: Unpack[DisputeAccountParams]
    ) -> Dispute:
        return cast(Dispute, await self._http.data(_accept(dispute_id, params, options)))

    async def create_test(
        self, *, options: RequestOptions | None = None, **params: Unpack[CreateTestDisputeParams]
    ) -> Dispute:
        return cast(Dispute, await self._http.data(_create_test(params, options)))

    async def close_test(
        self, dispute_id: str, *, options: RequestOptions | None = None, **params: Unpack[CloseTestDisputeParams]
    ) -> Dispute:
        return cast(Dispute, await self._http.data(_close_test(dispute_id, params, options)))
