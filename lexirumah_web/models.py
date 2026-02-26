from clld import interfaces
from clld.db.meta import CustomModelMixin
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
# re-exports
# -----------------------------------------------------------------------------
Contribution = common.Contribution
Source = common.Source

# -----------------------------------------------------------------------------
# specialized common mapper classes
# -----------------------------------------------------------------------------


@implementer(interfaces.ILanguage)
class Variety(HasFamilyMixin, CustomModelMixin, common.Language):
    pk = Column(Integer, ForeignKey("language.pk"), primary_key=True)
    glottocode = Column(Unicode)


@implementer(interfaces.IValue)
class Form(common.Value):
    pk = Column(Integer, ForeignKey("value.pk"), primary_key=True)
    orthographic = Column(Unicode)
    comment = Column(Unicode)


@implementer(interfaces.IParameter)
class Concept(CustomModelMixin, common.Parameter):
    pk = Column(Integer, ForeignKey("parameter.pk"), primary_key=True)
    representation = Column(Integer)
    """How represented is this concept in the languages? That is, for how many
    languages is this concept given?"""
    # english = Column(Unicode) # Already used as `name`
    indonesian = Column(Unicode)
    semanticfield = Column(Unicode)
    elicitationnotes = Column(Unicode)
    origin = Column(Unicode)
    concepticon_id = Column(Integer)
    comment = Column(Unicode)

    @property
    def concepticon_url(self):
        if self.concepticon_id:
            return "http://concepticon.clld.org/parameters/{0}".format(
                self.concepticon_id
            )
        else:
            return ""
