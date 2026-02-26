from clld.interfaces import IMapMarker, IValueSet
from clld.web.maps import LanguageMap, Map
from clld_glottologfamily_plugin import util
from clld_glottologfamily_plugin.util import LanguageByFamilyMapMarker
from clldutils.svg import data_url, icon
from zope.interface import implementer


@implementer(IMapMarker)
class LexirumahMapMarker(LanguageByFamilyMapMarker):
    def __call__(self, ctx, req):
        if IValueSet.providedBy(ctx):
            if ctx.language.family:
                return data_url(icon(ctx.language.family.jsondata["icon"]))
            return data_url(
                icon(
                    req.registry.settings.get("clld.isolates_icon", util.ISOLATES_ICON)
                )
            )
        return super(LanguageByFamilyMapMarker, self).__call__(ctx, req)


class LexirumahMap(Map):
    def get_options(self):
        return {"max_zoom": 11, "icon_size": 15}


class HighZoomLanguageMap(LanguageMap):
    def get_options(self):
        return {
            "center": [self.ctx.latitude, self.ctx.longitude],
            "zoom": 9,
            "no_popup": True,
            "no_link": True,
            "sidebar": True,
            "max_zoom": 13,
            "icon_size": 20,
        }


def includeme(config):
    """register custom map stuff"""
    config.registry.registerUtility(LexirumahMapMarker(), IMapMarker)
    config.register_map("languages", LexirumahMap)
    config.register_map("parameter", LexirumahMap)
    config.register_map("language", HighZoomLanguageMap)
