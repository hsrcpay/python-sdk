from __future__ import annotations

from typing import cast

from typing_extensions import Unpack

from .._http import AsyncHttp, Request, RequestOptions, SyncHttp, path_id
from .._resource import AsyncResource, SyncResource, check_metadata, opts, require, split_account
from ..types import (
    CreateInvoiceParams,
    Invoice,
    InvoiceLineItem,
    InvoiceLineItemParams,
    InvoicePayment,
    ListInvoicesParams,
    Page,
    PayInvoiceParams,
    UpdateInvoiceLineItemParams,
    UpdateInvoiceParams,
)


def _path(invoice_id: str) -> str:
    return f"/v1/invoices/{path_id(invoice_id, 'invoice_id')}"


def _line(invoice_id: str, line_id: str) -> str:
    return f"{_path(invoice_id)}/lines/{path_id(line_id, 'line_id')}"


def _create(params: CreateInvoiceParams, options: RequestOptions | None) -> Request:
    label = "invoices.create params"
    require(params, label, "customer_id", "currency")
    check_metadata(params, label)
    query, body = split_account(params)
    return Request("POST", "/v1/invoices", query=query, body=body, options=opts(options))


def _add_line(invoice_id: str, params: InvoiceLineItemParams, options: RequestOptions | None) -> Request:
    require(params, "invoices.lines.add params", "type", "description", "amount", "currency")
    return Request("POST", f"{_path(invoice_id)}/lines", body=dict(params), options=opts(options))


def _action(invoice_id: str, action: str, options: RequestOptions | None) -> Request:
    return Request("POST", f"{_path(invoice_id)}/{action}", options=opts(options))


def _pay(invoice_id: str, params: PayInvoiceParams, options: RequestOptions | None) -> Request:
    query, body = split_account(params)
    return Request("POST", f"{_path(invoice_id)}/pay", query=query, body=body, options=opts(options))


class InvoiceLines(SyncResource):
    """Lines of a draft invoice."""

    def add(
        self, invoice_id: str, *, options: RequestOptions | None = None, **params: Unpack[InvoiceLineItemParams]
    ) -> InvoiceLineItem:
        return cast(InvoiceLineItem, self._http.data(_add_line(invoice_id, params, options)))

    def update(
        self,
        invoice_id: str,
        line_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[UpdateInvoiceLineItemParams],
    ) -> InvoiceLineItem:
        req = Request("PATCH", _line(invoice_id, line_id), body={"line": dict(params)}, options=opts(options))
        return cast(InvoiceLineItem, self._http.data(req))

    def remove(self, invoice_id: str, line_id: str, *, options: RequestOptions | None = None) -> None:
        self._http.data(Request("DELETE", _line(invoice_id, line_id), options=opts(options)))


class AsyncInvoiceLines(AsyncResource):
    async def add(
        self, invoice_id: str, *, options: RequestOptions | None = None, **params: Unpack[InvoiceLineItemParams]
    ) -> InvoiceLineItem:
        return cast(InvoiceLineItem, await self._http.data(_add_line(invoice_id, params, options)))

    async def update(
        self,
        invoice_id: str,
        line_id: str,
        *,
        options: RequestOptions | None = None,
        **params: Unpack[UpdateInvoiceLineItemParams],
    ) -> InvoiceLineItem:
        req = Request("PATCH", _line(invoice_id, line_id), body={"line": dict(params)}, options=opts(options))
        return cast(InvoiceLineItem, await self._http.data(req))

    async def remove(self, invoice_id: str, line_id: str, *, options: RequestOptions | None = None) -> None:
        await self._http.data(Request("DELETE", _line(invoice_id, line_id), options=opts(options)))


class Invoices(SyncResource):
    def __init__(self, http: SyncHttp) -> None:
        super().__init__(http)
        self.lines = InvoiceLines(http)

    def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreateInvoiceParams]) -> Invoice:
        """Creates a draft invoice, optionally with its ``lines``."""
        return cast(Invoice, self._http.data(_create(params, options)))

    def list(self, *, options: RequestOptions | None = None, **params: Unpack[ListInvoicesParams]) -> Page[Invoice]:
        req = Request("GET", "/v1/invoices", query=params, options=opts(options))
        return cast("Page[Invoice]", self._http.page(req))

    def retrieve(self, invoice_id: str, *, options: RequestOptions | None = None) -> Invoice:
        return cast(Invoice, self._http.data(Request("GET", _path(invoice_id), options=opts(options))))

    def update(
        self, invoice_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateInvoiceParams]
    ) -> Invoice:
        check_metadata(params, "invoices.update params")
        req = Request("PATCH", _path(invoice_id), body={"invoice": dict(params)}, options=opts(options))
        return cast(Invoice, self._http.data(req))

    def delete(self, invoice_id: str, *, options: RequestOptions | None = None) -> None:
        """Deletes a draft invoice."""
        self._http.data(Request("DELETE", _path(invoice_id), options=opts(options)))

    def finalize(self, invoice_id: str, *, options: RequestOptions | None = None) -> Invoice:
        """Locks a draft: it becomes ``open`` and gets a number."""
        return cast(Invoice, self._http.data(_action(invoice_id, "finalize", options)))

    def pay(
        self, invoice_id: str, *, options: RequestOptions | None = None, **params: Unpack[PayInvoiceParams]
    ) -> InvoicePayment:
        """Charges an open invoice now. A declined charge is not an error: ``charged`` is ``False``."""
        return cast(InvoicePayment, self._http.data(_pay(invoice_id, params, options)))

    def mark_paid(self, invoice_id: str, *, options: RequestOptions | None = None) -> Invoice:
        """Records a payment collected outside HSRCPay."""
        return cast(Invoice, self._http.data(_action(invoice_id, "mark-paid", options)))

    def mark_uncollectible(self, invoice_id: str, *, options: RequestOptions | None = None) -> Invoice:
        return cast(Invoice, self._http.data(_action(invoice_id, "mark-uncollectible", options)))

    def void(self, invoice_id: str, *, options: RequestOptions | None = None) -> Invoice:
        return cast(Invoice, self._http.data(_action(invoice_id, "void", options)))


class AsyncInvoices(AsyncResource):
    def __init__(self, http: AsyncHttp) -> None:
        super().__init__(http)
        self.lines = AsyncInvoiceLines(http)

    async def create(self, *, options: RequestOptions | None = None, **params: Unpack[CreateInvoiceParams]) -> Invoice:
        return cast(Invoice, await self._http.data(_create(params, options)))

    async def list(
        self, *, options: RequestOptions | None = None, **params: Unpack[ListInvoicesParams]
    ) -> Page[Invoice]:
        req = Request("GET", "/v1/invoices", query=params, options=opts(options))
        return cast("Page[Invoice]", await self._http.page(req))

    async def retrieve(self, invoice_id: str, *, options: RequestOptions | None = None) -> Invoice:
        return cast(Invoice, await self._http.data(Request("GET", _path(invoice_id), options=opts(options))))

    async def update(
        self, invoice_id: str, *, options: RequestOptions | None = None, **params: Unpack[UpdateInvoiceParams]
    ) -> Invoice:
        check_metadata(params, "invoices.update params")
        req = Request("PATCH", _path(invoice_id), body={"invoice": dict(params)}, options=opts(options))
        return cast(Invoice, await self._http.data(req))

    async def delete(self, invoice_id: str, *, options: RequestOptions | None = None) -> None:
        await self._http.data(Request("DELETE", _path(invoice_id), options=opts(options)))

    async def finalize(self, invoice_id: str, *, options: RequestOptions | None = None) -> Invoice:
        return cast(Invoice, await self._http.data(_action(invoice_id, "finalize", options)))

    async def pay(
        self, invoice_id: str, *, options: RequestOptions | None = None, **params: Unpack[PayInvoiceParams]
    ) -> InvoicePayment:
        return cast(InvoicePayment, await self._http.data(_pay(invoice_id, params, options)))

    async def mark_paid(self, invoice_id: str, *, options: RequestOptions | None = None) -> Invoice:
        return cast(Invoice, await self._http.data(_action(invoice_id, "mark-paid", options)))

    async def mark_uncollectible(self, invoice_id: str, *, options: RequestOptions | None = None) -> Invoice:
        return cast(Invoice, await self._http.data(_action(invoice_id, "mark-uncollectible", options)))

    async def void(self, invoice_id: str, *, options: RequestOptions | None = None) -> Invoice:
        return cast(Invoice, await self._http.data(_action(invoice_id, "void", options)))
