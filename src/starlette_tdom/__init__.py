from collections.abc import Mapping, Callable
from contextlib import asynccontextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field
from string.templatelib import Template
from typing import Any

from starlette.applications import Starlette
from starlette.responses import PlainTextResponse, HTMLResponse
from starlette.routing import Route, Mount, WebSocketRoute
from starlette.staticfiles import StaticFiles
from starlette.requests import Request
from starlette.background import BackgroundTask
from tdom import html
from tdom.processor import ProcessContext


class _HTMLResponse(HTMLResponse):
    pass


@dataclass(frozen=True, slots=True)
class TdomCtxValue:

    request: Request


TdomCtx: ContextVar[TdomCtxValue|None] = ContextVar('TdomCtx', default=None)


@dataclass
class TdomTemplates:

    to_html: Callable[[Template, ProcessContext|None], str] = field(default_factory=lambda: html)

    #
    # A lot of monkey seeing and monkey doing without monkey knowing what they doing here
    # but sees it is OK for now.
    #
    def TemplateResponse(self,
        request: Request,
        template: Template,
        assume_ctx: ProcessContext|None = None,
        status_code: int = 200,
        headers: Mapping[str, str] | None = None,
        media_type: str | None = None,
        background: BackgroundTask | None = None,
    ) -> _HTMLResponse:
        with TdomCtx.set(TdomCtxValue(request=request)):
            content = self.to_html(template, assume_ctx)
        return _HTMLResponse(content, status_code, headers, media_type, background)


def get_tdom_ctx_value() -> TdomCtxValue:
    ctx = TdomCtx.get()
    if ctx is None:
        raise ValueError('Context must be set during template rendering.')
    else:
        return ctx

def url_for(name: str, **path_params: Any) -> str:
    # @TODO: Probably not effecient and not the correct args.
    return get_tdom_ctx_value().request.url_for(name, **path_params)
