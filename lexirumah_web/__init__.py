import collections  # noqa: F401

from clld.interfaces import IDomainElement, IMapMarker, IValue, IValueSet  # noqa: F401
from clld.web.icon import MapMarker  # noqa: F401
from clldutils.svg import data_url, icon, pie  # noqa: F401
from pyramid.config import Configurator

# we must make sure custom models are known at database initialization!
from lexirumah_web import models  # noqa: F401


def _(s: str) -> str:
    return s


_("Parameters")
_("Parameter")
_("Languages")
_("Language")


def main(global_config, **settings):
    """This function returns a Pyramid WSGI application."""
    config = Configurator(settings=settings)
    config.include("clld.web.app")

    return config.make_wsgi_app()
