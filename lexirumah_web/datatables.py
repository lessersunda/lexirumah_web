import html

from clld.db.models import common
from clld.db.util import get_distinct_values
from clld.web import datatables
from clld.web.datatables.base import Col, LinkCol, LinkToMapCol
from clld.web.datatables.parameter import Parameters
from clld.web.datatables.value import Values
from clld.web.util import concepticon
from clld.web.util.helpers import external_link
from clld_glottologfamily_plugin.datatables import FamilyCol
from clld_glottologfamily_plugin.datatables import FamilyCol as FamilyLinkCol
from clld_glottologfamily_plugin.models import Family
from sqlalchemy.orm import joinedload

from lexirumah_web import models


class TextCol(Col):
    def format(self, item):
        return html.escape(super().format(item))


class ItalicsCol(TextCol):
    def format(self, value):
        return "<i>{:}</i>".format(super().format(value))


class Words(Values):
    __constraints__ = [
        models.Concept,
        common.Parameter,
        models.Contribution,
        models.Variety,
        common.Language,
        models.Source,
    ]

    def base_query(self, query):
        query = Values.base_query(self, query)
        if self.concept:
            query = query.outerjoin(models.Variety.family)

        return query

    def col_defs(self):
        template = [
            FamilyLinkCol(
                self, "family", models.Variety, get_object=lambda i: i.valueset.language
            ),
            LinkCol(
                self,
                "lect",
                model_col=models.Variety.name,
                get_object=lambda i: i.valueset.language,
            ),
            LinkCol(
                self,
                "concept",
                model_col=models.Concept.name,
                get_object=lambda i: i.valueset.parameter,
            ),
            LinkCol(
                self, "Form (IPA)", sTitle="Form (IPA)", model_col=models.Form.name
            ),
            ItalicsCol(self, "orthography", model_col=models.Form.orthographic),
            TextCol(self, "comment", model_col=models.Form.comment),
            LinkCol(
                self,
                "source",
                model_col=models.Source.name,
                get_object=lambda i: i.valueset.references[0].source,
            ),
        ]
        if self.source:
            del template[6]
        if self.concept:
            del template[2]
        if self.variety:
            del template[1]
            del template[0]
        return template


class Languages(datatables.Languages):
    def base_query(self, query):
        return query.join(Family).options(joinedload(models.Variety.family)).distinct()

    def col_defs(self):
        return [
            LinkCol(self, "name"),
            Col(self, "Glottolog", model_col=models.Variety.glottocode),
            FamilyCol(self, "Family", models.Variety),
            Col(
                self, "latitude", sDescription="<small>The geographic latitude</small>"
            ),
            Col(
                self,
                "longitude",
                sDescription="<small>The geographic longitude</small>",
            ),
            LinkToMapCol(self, "m"),
        ]


class ConcepticonCol(Col):
    def format(self, item):
        if not item.concepticon_id:
            return ""
        return concepticon.link(
            self.dt.req, id=item.concepticon_id, label=item.description
        )


class ConcepticonLink(Col):
    __kw__ = {"bSearchable": False, "bSortable": False}

    def format(self, item):
        if item.concepticon_url:
            return external_link(item.concepticon_url)
        else:
            return ""


class Vocabulary(Parameters):
    def col_defs(self):
        return [
            LinkCol(self, "name", sTitle="Concept"),
            Col(
                self,
                "indonesian",
                model_col=models.Concept.indonesian,
                bSearchable=True,
            ),
            Col(
                self,
                "# lects",
                model_col=models.Concept.representation,
                bSearchable=False,
                sDescription="<small>The number of languages where this concept is given</small>",
            ),
            Col(
                self,
                "semantic_field",
                model_col=models.Concept.semanticfield,
                choices=get_distinct_values(models.Concept.semanticfield),
            ),
            ConcepticonLink(self, "Concepticon"),
        ]


def includeme(config):
    config.register_datatable("parameters", Vocabulary)
    config.register_datatable("values", Words)
    config.register_datatable("source", Words)
    config.register_datatable("languages", Languages)
