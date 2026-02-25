from clld.web import datatables  # noqa: F401
from clld.web.datatables.base import Col, LinkCol, LinkToMapCol  # noqa: F401
from sqlalchemy.orm import joinedload  # noqa: F401

from lexirumah_web import models  # noqa: F401


def includeme(config):
    """register custom datatables"""
