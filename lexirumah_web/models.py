from clld import interfaces
from clld.db.meta import Base, CustomModelMixin  # noqa: F401
from clld.db.models import common
from clld_glottologfamily_plugin.models import HasFamilyMixin
from sqlalchemy import Boolean  # noqa: F401
from sqlalchemy import String  # noqa: F401
from sqlalchemy import UniqueConstraint  # noqa: F401
from sqlalchemy import (
    Column,
    ForeignKey,
    Integer,
    Unicode,
)
from sqlalchemy.ext.declarative import declared_attr  # noqa: F401
from sqlalchemy.ext.hybrid import hybrid_property  # noqa: F401
from sqlalchemy.orm import backref, relationship  # noqa: F401
from zope.interface import implementer

# -----------------------------------------------------------------------------
# specialized common mapper classes
# -----------------------------------------------------------------------------


@implementer(interfaces.ILanguage)
class Variety(HasFamilyMixin, CustomModelMixin, common.Language):
    pk = Column(Integer, ForeignKey("language.pk"), primary_key=True)
    glottocode = Column(Unicode)


@implementer(interfaces.IParameter)
class Concept(CustomModelMixin, common.Parameter):
    pk = Column(Integer, ForeignKey("parameter.pk"), primary_key=True)
    concepticon_id = Column(Unicode)
