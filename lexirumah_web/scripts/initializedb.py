import collections

import cldfbench
from clld.cliutil import Data, bibtex2source
from clld.db.meta import DBSession
from clld.db.models import common
from clld.lib import bibtex
from clld_glottologfamily_plugin.util import load_families
from clldutils.color import qualitative_colors  # noqa: F401
from clldutils.misc import nfilter
from pycldf import Sources

import lexirumah_web
from lexirumah_web import models


def main(args):
    data = Data()
    props = args.cldf.tablegroup.common_props
    data.add(
        common.Dataset,
        lexirumah_web.__name__,
        id=props["rdf:id"],
        name=props["dc:title"],
        description=props["dc:description"],
        markup_description=props["dc:title"],
        domain=props["special:domain"],
        publisher_name=props["dc:publisher"],
        publisher_place=props["special:publisher_place"],
        publisher_url=props["special:publisher_url"],
        license=props["dc:license"],
        jsondata={
            "license_icon": props["special:license_icon"],
            "license_name": props["special:license_name"],
        },
    )

    contrib = data.add(
        common.Contribution,
        None,
        id="cldf",
        name=args.cldf.properties.get("dc:title"),
        description=args.cldf.properties.get("dc:bibliographicCitation"),
    )

    languages = []
    for lang in args.cldf.iter_rows(
        "LanguageTable", "id", "glottocode", "name", "latitude", "longitude"
    ):
        languages.append(
            (
                lang["glottocode"],
                data.add(
                    models.Variety,
                    lang["id"],
                    id=lang["id"],
                    name=lang["name"],
                    latitude=lang["latitude"],
                    longitude=lang["longitude"],
                    glottocode=lang["glottocode"],
                ),
            )
        )
    load_families(
        data, languages, glottolog_repos=cldfbench.catalogs.Glottolog.default_location()
    )

    for rec in bibtex.Database.from_file(args.cldf.bibpath, lowercase=True):
        data.add(common.Source, rec.id, _obj=bibtex2source(rec))

    refs = collections.defaultdict(list)

    for param in args.cldf.iter_rows(
        "ParameterTable",
        "id",
        "concepticonReference",
        "name",
        "Indonesian",
        "Semantic_Field",
    ):
        data.add(
            models.Concept,
            param["id"],
            id=param["id"],
            name=param["name"],
            concepticon_id=param["concepticonReference"],
            indonesian=param["Indonesian"],
            semanticfield=param["Semantic_Field"],
        )
    for form in args.cldf.iter_rows(
        "FormTable",
        "id",
        "form",
        "languageReference",
        "parameterReference",
        "source",
        "comment",
        "Local_Orthography",
    ):
        vsid = (form["languageReference"], form["parameterReference"])
        vs = data["ValueSet"].get(vsid)
        if not vs:
            vs = data.add(
                common.ValueSet,
                vsid,
                id="-".join(vsid),
                language=data["Variety"][form["languageReference"]],
                parameter=data["Concept"][form["parameterReference"]],
                contribution=contrib,
            )
        for ref in form.get("source", []):
            sid, pages = Sources.parse(ref)
            refs[(vsid, sid)].append(pages)
        data.add(
            models.Form,
            form["id"],
            id=form["id"],
            name=form["form"],
            orthographic=form["Local_Orthography"],
            comment=form["comment"],
            valueset=vs,
        )

    for (vsid, sid), pages in refs.items():
        DBSession.add(
            common.ValueSetReference(
                valueset=data["ValueSet"][vsid],
                source=data["Source"][sid],
                description="; ".join(nfilter(pages)),
            )
        )


def prime_cache(args):
    """If data needs to be denormalized for lookup, do that here.
    This procedure should be separate from the db initialization, because
    it will have to be run periodically whenever data has been updated.
    """
    data = DBSession()
    for concept in data.query(models.Concept):
        concept.representation = len(set(lang.language for lang in concept.valuesets))
