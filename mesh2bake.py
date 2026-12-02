bl_info = {
    "name": "Mesh2Bake",
    "author": "Alexzkh",
    "version": (2, 1, 3),
    "blender": (3, 6, 0),
    "location": "3D View > Sidebar > Mesh2Bake",
    "description": "Low/High tools & Marmoset workflow",
    "category": "3D View",
}

import re
import math
import json
import subprocess
import hashlib
import shutil
import os
import base64
import tempfile
from pathlib import Path
from datetime import datetime
import bpy
import bpy.utils.previews
from bpy.props import EnumProperty, StringProperty, BoolProperty


# CUSTOM ICONS BEGIN
CUSTOM_ICON_DATA = {
    "low": "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAABuklEQVR4nO1Z243DIBBMIW4kny7ChaSR9HIF5PcaSSEXIjkSIhgvZh+zvh2JnwQPM2PYELhcAoFAIBBQx/z4uaX2XNvNWo8aMuN/RTt3EMncNbXfivGyvftcrfWyocP4uYJI4qfU7jsm78Q+k7UfMjqMTyPPQKJR4EjTmrBcMAvlqPEKn48gpIVyB8sG7TcEE4RlsTItlEhVWl1LIlogpt+3LsoyXDgG2jIPsVPbCeLJMQDUm6/oa84EjgFaaw15CagFgFgERQNA/xmUDWD9DHYjpBJA9h3cVlg1gBGhO2MeDtYkgKyv+d9h0wDW/qYHIuYBZM+ZHInBBJA9r3ooChdAxqNyLA4bQMYnejECH4A7XjdCpXjdCJXidSNUiteNUCleN0KleN0IleJ1I1SK141QKV43QqV4S8IZdMs6b2yxR3nFLka4hM4KFyMiV2OjAewY/8zU8auxdTD2C8mjAUhoIYNz8N4ATI1XxKgeXm4VOK56dBgjQVACgDXOIbQVAMcMM0FPELUA3BrP0VGsKJ/pFzguEIOgNF/GSxCmNXaB40JHEOcyXqJRKPELHCeyIP6X8UAgEAgA4QUXBa6Y35tOnQAAAABJRU5ErkJggg==",
    "high": "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAACWklEQVR4nO1a0XXDIAzMIFkkg3iQzNH3PASfGSSL5LNDpE7rNtQV4gRIyCn3Hj8xkXVn6YyxD4eBgYGBgQFzhLf38zJu6zj3zscMEfH7Zry2EAu50zKuBPHteMw59c63GQTEX0uIJfnjMuYMyRmcc+zNB4aA+LHmPy7BGBxU1kC7+DTKWuJEvH0IARrcrSI+J2o/oyxwdtEVAyqqjxASs0qI9CA1MfEngvh1jdXPKGtOzpGK5sBimQuRICAuv0RZXxPEs+0CtCFbbRIBUuSL+i5z9eaCeJwQxQYcn6Cp8RgLcJfGo07QxIE7tICZAB5NUFUA77dBXQHW39wuhEwEiI65WwqbChDNcfMw1EWAaG6uR2sfhz/7vFW+EIQCTGDPlmyIfA92dedJgDNACt0SO+9RgGn9rXpTlIrbTYDAPGVxiQqEoJwdEmBtJXUBkkaEJBoKXoyAcclWKmf+DJy6Un8S1irVTGWxt+By5olEiTL+Wd5aChDSy2Z9E2ROPhsIMGcugt1dIFN+WgLk2tBOgGgOZUCXwN8xoETDl7NfiPgpI7YXQCtRTWFh9ChVq9aCYGlWwdhctQUQ3a4yYvlZCksFiI6huzxmCywISIKSREPBtjgYlxS4nPkzMPxiBL1SgXhoCToPWU1ejMCvxrRKlYqbIf7LQ1qIgG5Jq2xcbARAN1q6vSXWFsCeOJGQ6eYlILrbL0Wqtq9D4+12NZQkyglQI2xXSISgBNgt8RigUVLH9/+hZAxQCD/OrgWgrH0bXCsIhHgt4lswRunf4FoiEuJ/ER8YGBgYcIQP4ZBMDj6EVYoAAAAASUVORK5CYII=",
    "both": "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAABBklEQVR4nO3ZQQrCMBCF4V7NQ+QSXsVbdCXdeQBP050eIqallCIIaUjeTO3/4O2EzHxSC6brCCGlud5fYar1HCZZlo9Lz4eQlh42AIP1PPIAAAAApwcwfwuYv4YtB/DwBZiGRxAAAcDl+QipY2oUdTor63lWASiXXxE8AaiXn5sJ0P4t4Blgg9DuFVg6mNdzdgcAAACoOlh/e4fUMTWKOp1V/iPZAEC5/IrgCUC9/FwAvAKoz9kdAAAAAAAAAAAAAAAAAAAAACr0e7BfnwPAEUDVq7FMgPK/sBoAVL0czQDIvhyVANSOajAAAADgGACqWu+9BoCjXY3VTn+0y1FCCCGEEEL+Nx+zo7FU+xNpNAAAAABJRU5ErkJggg==",
    "all": "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAAsklEQVR4nO3YsQ2DQAxAUZZkF1bLFtmBQQihSEdjzFnE70tuz6dXgHTTJEmSdNLyes/7rPtsSfM9a67aEwHIvNTvclV7IgDZlzqmag+AqwB3nTNqT9mBAAAAAAAAAAAAAAAAAPBogKyp2gMgAND+Saz3o6ik3rX/CI76PY3aEwHIvtQxVXsAXAW465xRe8oOBAAAAAAAAAAAAAAAAIBHA2RN1R4AAYD2T2K9H0UlSdLf9gEecHKkwkNS6gAAAABJRU5ErkJggg==",
    "collection": "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAA5UlEQVR4nO2awQ2DQAwEKYRGKIQm8qMtHunmKkghCVGOKIp4cGQXx9KM5O/KHh0y4ug6AAAAAAAAgDflehmXui11F9QzZ4yeqQnh8J81RM+1G8Pw60noo2fbhUlAHgnfjf+QM21ImJW9WlAJqFlzOglKATVvS8Kk6NWCQUBv2iyeFawWEC3hLwTU3CFAQHv/LgE1W/mWmU/AGSBALaC81limkgtIXQgQCIg+0rGPQHNAMAhAAAIQgAAEIAABCEAAAhCAAAQggC9CCDggIOIKy1WHrsZOv71xDV+y/Z8EAAAAAADg5gFFVixcOgAa2gAAAABJRU5ErkJggg==",
    "pair": "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAB5ElEQVR4nO2ZPU7EMBBG91op9xARNQWn2I4SJGoKJKSUEQ30UCFxAQoKui05RPBIthQFj+O/kf0ZP2maVTTy91YZO8nh0Ol0Op1OMsfX50HVyNRQen2iqICzqmWn5tLrFMEzfJsSAsO3JSEyfBsSHOFnywBkry2dI4qYQM1ISAkCL0Hv80kBoCXo+zl54bASGAFjZC88CTkF6H5YEnIL0D1xJEgI0H0xJOQagkzv+iXk2AZ3+kNIEF2ko3897xMKSUieNVmRlCA1bLMjJQFGAJEiYbr9GVSN2zo9ft5dvLxhCCBiJKigs6rFVdcPXxgCiBAJPuEtEuoWQPhICAm/kVDPNujCJSEm/KrqOQztYZNA/yIXjAbf1fxxvnx6X6hc15bO5s1aAhfo5v77fGRemjYjgQuymfChtwyGBL3PR4Vf9cCVoA820eFXfTAl2ATQkAsJv+qFJ8EmgI65x8jP53ASbALot8SeOBIkBOi+GBIYAVkWCSGB2wb/mwTRRTr61/PwVEhCXY/PkhKkhm12pCTACCAkJEAJIHJLgBNA5JQAMQRt5JAAsQ26SJEAcRDyISZIM+ENrkDT369HbYU3OIL5FHZ4Q6SENsIbAiW0Fd7gKaHN8IaJ+XyuC2Of73Q6nU7l/AKTG38TvoHdHgAAAABJRU5ErkJggg==",
    "finish": "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAABeElEQVR4nO2a2w2DMAxFGYRFGIQRMgDTdAd26C+LdJCWqm6FUBLysLFD75HyV13so5a82nUAAAAAAAAAAMAPd7+N63is48kw3jmjdk9ZMDa/HYN2X8kINP/9JvTavSUhJKAdCfvCK3Imj4SZs1YRuARQ1tycBE4BlOeTMHHUKoKAgF5oZpGZgrkFaEswIYByBwUB+fVLCaBszlVmewIKatm+QJNmj8sIcP7Z43BJfQkBgeb/QwC9J3zNX/8nUNs8ZbQpINL8kpmjK8B95vus/X+k+ewdpKqAwmkrtEAq2j6rCQg0EpXgwkvk4rMDawKCEiSar6mfJcCF5+9597nY5qjq/NDCSzAq4aD56hNkdQGUEZSwjkWqeZb6OQRQTkiCWPMs9XMJoKwUCawXJ6YEUF5MAvsBqTkBlHna6bBJAZSbvUosfI5NAZSdvU8oeIZdAWcAARDALKD1AQEFAjSusKRG0dXY6bc3Us271v6fBAAAAAAAAADSvABSb4M3YudB5gAAAABJRU5ErkJggg==",
    "export": "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAABQklEQVR4nO2aQQ6CMBBFuZYH8Qq9lnuuRTyHQqyJEtrOQEun5b1kNgSm859uGB0GAACog3s8b0vVnqMKc/BxrpevsfY8p7IKfy0JgfDXkJAI37cEYfg+JSjD9yVhZ/g+JETCT8Jr7UqIhF+u3zeu32PP1M6jIhUkJEDyrHkkAWICpD1MIh08JUDTywyagSUCtD2r4j5vdeJBpQL8vSEJdt4iAwKCn5JGgL9/S4IdAQurIaNfUa0Abf9qOOGCY48ATX/z7BXQDQhAAAIQgIDWBPihJ1+Hhi0hIOd8oQN+NzbTwV4lBGSbL3TA38AHe5UQkG2+4gcgAAEIQAACLi5ga4V2aNHRlADfL+uKqzkBvme2FVeTAnKCAAQgAAEIQAACEHCaAOuFgAICQv/js1hFtsLfvXvtcMnwzvqPLAAAAAAWeAOBgMBYuszKkwAAAABJRU5ErkJggg==",
    "update": "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAACDklEQVR4nO1a2Y2EMAylEBqhj0wh08gUkt/92A5ohEJmQZORoqztBOIDhJ/kP4TtF185hsHhcDgcDofD4VBD+P155GJtjyhWB6dVXqvMq7wrMqdvJ2u7u7A6MCZHlganMVnSP0Zrf5qROX7UaUx2EbF++9yiSdJXTGnPirdExJPQ/y/qNJ2PjQ7EsgBmEhsJjIXuB1ZfNBwfK0bvzuPG+jE3fBPr2jpQcZ4M1x06etJKnADMsLhnxRv0TAdJkCOAyPnuVc90fOeHo0VThoAUlpBC1okuFbeersJPAJH3bCsP6GvpMGoEQCEpW2wGMuoo4d1jpNWAqr3KqJr0t+wnxAiAVl8k9Ct2tEYDOwFl7i+sCvbZUhvAeAkIn5ZUKnixKThuF9UmWQmAFJ1imxrwQYmVgLL4mIU/hnKRuH+u3vqOIGTDE/ePZSssI1KB5FugxOplCGCHE+AE3JyADU7ARdqgGM48CKW2t6Wp3G3SWUdhYFMksz+50mZIUtlptsMmNiFpoH4gktkDHYzIRWUwPhIDbIG2wLK2IFGg3hIDfFIsX5MI5tVSAQl9vUhEDFCZDpGxXL8WISEoaghBvM1UiqTCO/BfjlK3Q3atmKgH35yUvh436UClgVYPJOydz0GEaGk0+xOZ06ASrhzCklaiyMKX2/nLvhe810NJCOGOT2VrKAugtT0Oh8PhcDjuiT8XrVbrDcSYBQAAAABJRU5ErkJggg==",
    "brand": "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAACzklEQVR4nO1ZwXHjMAxMIW7ETxWhQlRHZlhEnv5dAfdlI36mCIe5QTQQtEuBEpWML9gZPkzJpLBcLCHq5SUQCAQCgUAgEAgEAoFAoAHD3z+X0m7SLt8179vr+6W0m7Rvm3eBEvBU2sO06ex5S8BTaQ/TTp93RgnyWtodBP/VPq9de89bgryWdgfBf7XPa93nnSFyTyDgVOk/LE+RewIBp0p/37QogYxg1bNeaVFGBmoY985bAhnBqme90qKMDNSwe94ZyuTcuU68ockklcnZ1c2V/1gSHodMkgSSPYEIcVYNLpMkJpeVEu5AAfoaIsJvkuThd0m5kjorEmXVqZSBKqwHzKtdSZ1tNYDgD+3xJI1WUgbBQ/mC3QC6P0kjmkL6gdG2tttQiAoe4IHRtjaae5g3rMgiKljN6yGgKf/VOMwHvAQspGu8IYsS7A4wkVTaTUDTDqDGYDuBlwC0ytTQiHHCsZoIkN9IwrDaG3CVOKeQlwD5jSTM8h1VidpA9xOg+mm1N1SqRM/YtYckck4idVYlZs/YTQTINVbtVavEgwTc1IraFUZ9/2R/CgHqHpTjnirxCAHjRq5Pcs/5BMh91uU3d4kGE5xzXRMgv63LzwWOJQB5QzcC5N5R3b9ZK+zYBpMlwATK+m/EG56GAOTqLQQslPR0BKi+Wq2/IOANvCvUxn4KAqTfFkWTJQCY4/km+AMEaCLsy5Ct+voQgPbyvQRIDeH2AEDACGS+SA+7C8j/mz3AFjr0bM9DAKkSPa/DyQSszU5LflL9oyHE7gSu12H3gcgWAUOfA5E7IGBrF0BVou9ARD385pEYI4CQ6HqTBIZ2ZBtcqaQJw8ahKCKAENfrUHRiBBDi+nw5qkhZ53bypk4DEexsT+d2Iqlz/Fhcg5hZrZ39YYS1/h9GNIbf+mnMguT6//9xVGP4zZ/HA4FAIBAIBAKBQCAQCDwtPgCeSjUF/PgFDwAAAABJRU5ErkJggg=="
}
# CUSTOM ICONS END

_custom_previews = None
_custom_icon_directory = None


def custom_icon(name):
    return _custom_previews[name].icon_id if _custom_previews and name in _custom_previews else 0


def load_custom_icons():
    global _custom_previews, _custom_icon_directory
    _custom_icon_directory = tempfile.TemporaryDirectory(prefix='low_high_icons_')
    _custom_previews = bpy.utils.previews.new()
    try:
        for name, data in CUSTOM_ICON_DATA.items():
            path = Path(_custom_icon_directory.name) / (name + '.png')
            path.write_bytes(base64.b64decode(data))
            _custom_previews.load(name, str(path), 'IMAGE')
    except Exception:
        unload_custom_icons()
        raise


def unload_custom_icons():
    global _custom_previews, _custom_icon_directory
    if _custom_previews is not None:
        bpy.utils.previews.remove(_custom_previews)
        _custom_previews = None
    if _custom_icon_directory is not None:
        _custom_icon_directory.cleanup()
        _custom_icon_directory = None


def matches_suffix(name, suffix):
    # Underscores, hyphens, spaces and dots separate naming tokens.
    # Avoid matching unrelated words such as flower or highlight.
    return re.search(r"(?:^|[\W_])" + re.escape(suffix) + r"(?=$|[\W_])",
                     name, flags=re.IGNORECASE) is not None


NAMING_SYSTEMS = (('low', 'high'), ('lp', 'hp'))


def detect_naming_system(names):
    # Count each mesh once per system, including currently hidden meshes.
    names = tuple(names)
    counts = tuple(sum(any(matches_suffix(name, tag) for tag in system)
                       for name in names) for system in NAMING_SYSTEMS)
    index = 1 if counts[1] > counts[0] else 0
    return NAMING_SYSTEMS[index], counts


def matches_mode(name, mode, system):
    if mode == 'all':
        return True
    tags = system if mode == 'both' else (system[0 if mode == 'low' else 1],)
    return any(matches_suffix(name, tag) for tag in tags)


def paired_name(name):
    """Replace exactly one standalone poly tag, preserving the rest of the name."""
    pattern = r"(?<![^\W_])(low|high|lp|hp)(?=$|[\W_])"
    tags = list(re.finditer(pattern, name, flags=re.IGNORECASE))
    if len(tags) != 1:
        return None
    match = tags[0]
    original = match.group()
    replacement = {'low': 'high', 'high': 'low', 'lp': 'hp', 'hp': 'lp'}[original.lower()]
    if original.isupper():
        replacement = replacement.upper()
    elif original.istitle():
        replacement = replacement.title()
    return name[:match.start()] + replacement + name[match.end():]


def name_has_base(name, base):
    name, base = name.casefold(), base.casefold()
    return (name == base or (name.startswith(base) and
            re.match(r"[\W_]", name[len(base):len(base) + 1]) is not None))


def find_pair_group(active_name, names):
    """Assign each low to the most specific matching high name."""
    names = tuple(names)
    highs = [name for name in names if paired_name(name) is not None
             and any(matches_suffix(name, tag) for tag in ('high', 'hp'))]

    def owner(low_name):
        if (paired_name(low_name) is None or
                not any(matches_suffix(low_name, tag) for tag in ('low', 'lp'))):
            return None
        candidates = [high for high in highs if name_has_base(low_name, paired_name(high))]
        if not candidates:
            return None
        length = max(len(paired_name(high)) for high in candidates)
        best = [high for high in candidates if len(paired_name(high)) == length]
        # Prefer exact case when otherwise identical names differ only by case.
        exact = [high for high in best if low_name == paired_name(high)]
        if len(exact) == 1:
            return exact[0]
        return best[0] if len(best) == 1 else None

    high = active_name if active_name in highs else owner(active_name)
    if high is None:
        return ()
    lows = [name for name in names if owner(name) == high]
    return (high, *lows) if lows else ()


def reveal_collections(layer_collection, target_collections):
    """Reveal only included collection paths containing matching meshes."""
    if layer_collection.exclude:
        return False
    needed = layer_collection.collection.as_pointer() in target_collections
    for child in layer_collection.children:
        needed = reveal_collections(child, target_collections) or needed
    if needed:
        layer_collection.hide_viewport = False
        layer_collection.collection.hide_viewport = False
    return needed


def finish_name_parts(name, system):
    pattern = r"(?<![^\W_])(" + "|".join(map(re.escape, system)) + r")(?=$|[\W_])"
    matches = list(re.finditer(pattern, name, flags=re.IGNORECASE))
    if not matches:
        return None
    if len(matches) != 1:
        raise ValueError("Ambiguous naming tags: " + name)
    tag = matches[0]
    base = name[:tag.start()].rstrip("_-. ")
    if not base:
        raise ValueError("No group name before poly tag: " + name)
    return base, 'Low' if tag.group().casefold() == system[0] else 'High'


def uv_face_tile(coords):
    """Allow vertices on tile edges, but reject faces crossing tile boundaries."""
    if not coords or any(not math.isfinite(c) for uv in coords for c in uv):
        raise ValueError("Invalid UV coordinates")
    u = math.floor(sum(uv[0] for uv in coords) / len(coords))
    v = math.floor(sum(uv[1] for uv in coords) / len(coords))
    if not 0 <= u <= 9 or v < 0:
        raise ValueError("UV outside the UDIM grid")
    eps = 0.000001
    if any(not (u - eps <= x <= u + 1 + eps and v - eps <= y <= v + 1 + eps)
           for x, y in coords):
        raise ValueError("A UV face crosses a UDIM boundary")
    return 1001 + u + 10 * v


class FinishValidationError(ValueError):
    def __init__(self, message, obj):
        super().__init__(message)
        self.obj = obj


def focus_finish_problem(context, obj):
    """Reveal the object's collection path even when excluded from the view layer."""
    targets = {col.as_pointer() for col in obj.users_collection}

    def reveal(layer):
        needed = layer.collection.as_pointer() in targets
        for child in layer.children:
            needed = reveal(child) or needed
        if needed:
            layer.exclude = False
            layer.hide_viewport = False
            layer.collection.hide_viewport = False
            layer.collection.hide_select = False
        return needed

    reveal(context.view_layer.layer_collection)
    context.view_layer.update()
    for other in context.view_layer.objects:
        other.select_set(False)
    obj.hide_viewport = False
    obj.hide_select = False
    obj.hide_set(False, view_layer=context.view_layer)
    obj.select_set(True, view_layer=context.view_layer)
    context.view_layer.objects.active = obj

    # Clear Outliner filters that could conceal the offending mesh.
    for window in context.window_manager.windows:
        if window.scene != context.scene or window.view_layer != context.view_layer:
            continue
        for area in window.screen.areas:
            if area.type != 'OUTLINER':
                continue
            space = area.spaces.active
            space.display_mode = 'VIEW_LAYER'
            space.filter_text = ''
            for prop in ('use_filter_object_mesh', 'use_filter_object_content'):
                if hasattr(space, prop):
                    setattr(space, prop, True)
            if hasattr(space, 'filter_state'):
                space.filter_state = 'ALL'
            region = next((r for r in area.regions if r.type == 'WINDOW'), None)
            if region is not None:
                with context.temp_override(window=window, area=area, region=region):
                    bpy.ops.outliner.show_active()
            area.tag_redraw()


def mesh_udims(obj):
    uv = obj.data.uv_layers.active
    if uv is None or not obj.data.polygons:
        raise FinishValidationError("Low mesh has no UV faces: " + obj.name, obj)
    tiles = set()
    for face in obj.data.polygons:
        try:
            tiles.add(uv_face_tile([tuple(uv.data[i].uv) for i in face.loop_indices]))
        except ValueError as exc:
            raise FinishValidationError("%s: %s" % (obj.name, exc), obj) from exc
    return tiles


def mesh_udim(obj):
    tiles = mesh_udims(obj)
    if len(tiles) != 1:
        raise FinishValidationError("Low mesh spans multiple UDIMs: " + obj.name, obj)
    return next(iter(tiles))


def build_finish_plan(meshes):
    meshes = tuple(meshes)
    system, counts = detect_naming_system(obj.name for obj in meshes)
    if not any(counts):
        raise ValueError("No low/high or LP/HP meshes found")
    groups = {}
    skipped = 0
    for obj in meshes:
        parts = finish_name_parts(obj.name, system)
        if parts is None:
            skipped += 1
            continue
        base, kind = parts
        group = groups.setdefault(base.casefold(), {'name': base, 'Low': [], 'High': []})
        group[kind].append(obj)
    plan = []
    for group in groups.values():
        if not group['Low']:
            raise ValueError("No matching low meshes for group: " + group['name'])
        for obj in group['Low']:
            mesh_udims(obj)
        for kind in ('Low', 'High'):
            for obj in group[kind]:
                if (not finish_editable(obj) or any(not finish_editable(col) for col in obj.users_collection)):
                    raise ValueError("Object or its collection is read-only: " + obj.name)
                plan.append((obj, group['name'], kind))
    return plan, skipped


def finish_editable(data):
    # Blender 3.6 does not expose ID.is_editable.
    return (getattr(data, 'is_editable', data.library is None)
            and data.override_library is None)


class LOWHIGH_OT_build_finish(bpy.types.Operator):
    bl_idname = "object.low_high_build_finish"
    bl_label = "Build Finish"
    bl_description = ("Save a backup blend, then move scene meshes into "
                      "Finish / part name / Low or High; converts an older Finish too")
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'

    def execute(self, context):
        if not bpy.data.filepath or not bpy.data.is_saved:
            self.report({'ERROR'}, "Save this blend file first, then click Build Finish again")
            return {'CANCELLED'}
        old_root = bpy.data.collections.get('Finish')
        if old_root is not None and old_root not in list(context.scene.collection.children_recursive):
            self.report({'ERROR'}, "Finish belongs to another scene; rename it before building")
            return {'CANCELLED'}
        if not finish_editable(context.scene.collection):
            self.report({'ERROR'}, "Scene collection is read-only")
            return {'CANCELLED'}
        try:
            meshes = [obj for obj in context.scene.objects if obj.type == 'MESH']
            plan, skipped = build_finish_plan(meshes)
        except (ValueError, RuntimeError) as exc:
            if isinstance(exc, FinishValidationError):
                try:
                    focus_finish_problem(context, exc.obj)
                except (RuntimeError, TypeError, AttributeError) as focus_exc:
                    print("Could not fully reveal Finish problem:", focus_exc)
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}

        original_path = Path(bpy.data.filepath)
        backup = original_path.with_name(
            original_path.stem + '_before_Finish.blend')
        pending = original_path.with_name(
            original_path.stem + '_before_Finish_pending_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.blend')
        try:
            result = bpy.ops.wm.save_as_mainfile(
                filepath=str(pending), copy=True, check_existing=True)
            if 'FINISHED' not in result or not pending.is_file() or pending.stat().st_size == 0:
                raise RuntimeError("Backup file was not saved")
            # Replace the single backup only after a complete new file was saved.
            # A unique intermediate filename avoids Blender's .blend1 save rotation.
            os.replace(pending, backup)
        except (RuntimeError, OSError) as exc:
            try:
                pending.unlink(missing_ok=True)
            except OSError:
                print('Could not remove incomplete backup:', pending)
            self.report({'ERROR'}, "Backup failed; nothing moved: %s" % exc)
            return {'CANCELLED'}

        created = []
        originals = {obj: tuple(obj.users_collection) for obj, _, _ in plan}

        def new_collection(name, parent):
            col = bpy.data.collections.new(name)
            created.append(col)
            parent.children.link(col)
            return col

        try:
            root = new_collection('Finish_Building' if old_root else 'Finish', context.scene.collection)
            root['low_high_finish'] = 2
            groups, destinations = {}, {}
            for obj, base, kind in plan:
                key = base
                if key not in groups:
                    groups[key] = new_collection(base, root)
                    groups[key]['low_high_base'] = base
                    for label in ('Low', 'High'):
                        role_name = '%s_%s' % (base, label)
                        # Keep the base name readable if it is already used elsewhere.
                        if bpy.data.collections.get(role_name) is not None:
                            role_name = 'Finish_%s_%s' % (base, label)
                        destinations[(base, label)] = new_collection(role_name, groups[key])
                        destinations[(base, label)]['low_high_role'] = label
                target = destinations[(base, kind)]
                # Link the same object before removing its old collection links.
                target.objects.link(obj)
            # Remove only original links, after all new tile links exist.
            for obj, collections in originals.items():
                for col in collections:
                    col.objects.unlink(obj)
        except Exception as exc:
            # Restore the original links before removing any new collection.
            try:
                for obj, collections in originals.items():
                    for col in collections:
                        if obj.name not in col.objects:
                            col.objects.link(obj)
                for col in reversed(created):
                    bpy.data.collections.remove(col)
            except Exception as rollback_exc:
                self.report({'ERROR'}, "Restore backup %s: %s" % (backup, rollback_exc))
                return {'CANCELLED'}
            self.report({'ERROR'}, "Move cancelled and reverted: %s. Backup: %s" % (exc, backup))
            return {'CANCELLED'}

        if old_root is not None:
            # Prune only empty, exclusively-owned old collections. Preserve anything
            # unclassified or shared with another scene/parent in a residual archive.
            def prune(col):
                for child in list(col.children):
                    if child.users == 1:
                        prune(child)
                if not col.objects and not col.children and col.users == 1:
                    bpy.data.collections.remove(col)
            old_root.name = 'Finish_Previous_' + datetime.now().strftime('%Y%m%d_%H%M%S')
            prune(old_root)
            root.name = 'Finish'
            # Names previously occupied by old folders are now available.
            for base, group in groups.items():
                group.name = base
                for label in ('Low', 'High'):
                    destinations[(base, label)].name = '%s_%s' % (base, label)
        print("Mesh2Bake backup:", backup)
        self.report({'INFO'}, "Moved %d meshes; skipped %d. Backup: %s" %
                    (len(originals), skipped, backup.name))
        return {'FINISHED'}


def collect_marmoset_groups(scene):
    root = next((col for col in scene.collection.children_recursive if col.name == 'Finish'), None)
    if root is None:
        raise ValueError("Build Finish first: no Finish collection in this scene")
    groups = []
    for group_col in sorted(root.children, key=lambda col: col.name):
        if re.fullmatch(r"\d{4,}(?:\.\d{3,})?", group_col.name):
            raise ValueError('Old UDIM hierarchy found. Click Build Finish to convert it first')
        entry = {'base': group_col.get('low_high_base', group_col.name), 'Low': [], 'High': []}
        for role_col in group_col.children:
            role = role_col.get('low_high_role')
            if role is None:
                name = re.sub(r"\.\d{3,}$", '', role_col.name)
                role = next((r for r in ('Low', 'High') if name == r or name.endswith('_' + r)), None)
            if role in ('Low', 'High'):
                entry[role].extend(obj for obj in role_col.all_objects if obj.type == 'MESH')
        for role in ('Low', 'High'):
            entry[role] = sorted(set(entry[role]), key=lambda obj: obj.name)
            if not entry[role]:
                raise ValueError("Missing %s meshes: %s" % (role, entry['base']))
        if set(entry['Low']) & set(entry['High']):
            raise ValueError("Same object in Low and High: " + entry['base'])
        entry['udims'] = sorted({tile for obj in entry['Low'] for tile in mesh_udims(obj)})
        groups.append(entry)
    if not groups:
        raise ValueError("Finish has no bake groups")
    low_groups = {}
    base_names = set()
    labels = {}
    for group in groups:
        label = re.sub(r"[^A-Za-z0-9_]+", '_', group['base']).strip('_')[:24] or 'Part'
        labels[group['base']] = re.sub('low|high', 'Part', label, flags=re.IGNORECASE)
    for group in groups:
        if group['base'].casefold() in base_names:
            raise ValueError('Duplicate part name: ' + group['base'])
        base_names.add(group['base'].casefold())
        # Keep _low/_high out of the group prefix; only the role is a loader flag.
        label = labels[group['base']]
        digest = hashlib.sha256(group['base'].casefold().encode('utf-8')).hexdigest()[:10]
        collision = sum(value.casefold() == label.casefold() for value in labels.values()) > 1
        group['alias'] = '%s_%s' % (label, digest) if collision else label
        group['file'] = 'Part_' + group['alias'] + '.fbx'
        for obj in group['Low']:
            if obj in low_groups:
                raise ValueError("Low mesh occurs in multiple bake groups: " + obj.name)
            low_groups[obj] = group['alias']
    return groups


TOOLBAG_SETUP_SCRIPT = '''# Generated by Mesh2Bake / Alexzkh. Run in Toolbag 5.
import json
from pathlib import Path
import mset

try:
    ROOT = Path(__file__).resolve().parent
except NameError:
    ROOT = Path(mset.getPluginPath()).resolve().parent
manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
project = ROOT / "Finish_Bake.tbscene"
if project.exists():
    raise RuntimeError("Finish_Bake.tbscene already exists. Open it instead of running setup again.")
# Add new bakers; never clear or replace the user's current scene.
created = []
try:
    baker = mset.BakerObject()
    created.append(baker)
    baker.name = "Finish_Bake"
    baker.tileMode = 2
    baker.geometryMode = 0
    baker.outputWidth = manifest["resolution"]
    baker.outputHeight = manifest["resolution"]
    baker.outputPath = str(ROOT / "textures" / "Finish.png")
    for group in manifest["groups"]:
        baker.importModel(str(ROOT / group["file"]))
    for obj in mset.getAllObjects():
        if isinstance(obj, mset.ExternalObject):
            obj.autoReload = True
    mset.saveScene(str(project))
except Exception:
    for baker in reversed(created):
        baker.destroy()
    raise
print("Created " + str(project) + ". Check cage distances and output maps before baking.")
'''


def export_marmoset_package(context, directory, resolution, prepared_groups=None):
    groups = prepared_groups if prepared_groups is not None else collect_marmoset_groups(context.scene)
    # Each export is isolated in its own folder and never overwrites an older project.
    output = Path(directory) / ('Finish_Marmoset_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    output.mkdir(parents=True, exist_ok=False)
    (output / 'textures').mkdir()
    manifest = {'version': 2, 'layout': 'parts', 'toolbag': 5, 'resolution': resolution,
                'source_blend': bpy.data.filepath, 'groups': []}
    original_scene = context.window.scene
    staging = bpy.data.scenes.new('LowHigh_Export_Temporary')
    staging.unit_settings.system = original_scene.unit_settings.system
    staging.unit_settings.scale_length = original_scene.unit_settings.scale_length
    temporary_objects, temporary_meshes = [], []
    try:
        for group in groups:
            pending = []
            manifest_group = {'udims': group['udims'], 'name': group['base'], 'file': group['file'],
                              'quick_loader': group['alias'], 'low': [], 'high': []}
            for role in ('Low', 'High'):
                for source in group[role]:
                    # A name-based identity remains stable when other parts/objects
                    # are inserted or reordered. Existing exports are reused on update.
                    suffix = hashlib.sha256(source.name.encode('utf-8')).hexdigest()[:10]
                    name = group.get('export_names', {}).get((role, source.name),
                        '%s_%s_%s' % (group['alias'], role.lower(), suffix))
                    obj = source.copy()
                    temporary_objects.append(obj)
                    obj.name = name
                    if obj.name != name:
                        raise ValueError('Export object name already exists in Blender: ' + name)
                    world = source.matrix_world.copy()
                    obj.parent = None
                    obj.constraints.clear()
                    obj.animation_data_clear()
                    obj.matrix_world = world
                    obj.hide_viewport = False
                    obj.hide_render = False
                    obj.hide_select = False
                    staging.collection.objects.link(obj)
                    pending.append((obj, source.name, role))
                    manifest_group[role.lower()].append({'source': source.name, 'export': obj.name})
            manifest['groups'].append(manifest_group)
            context.window.scene = staging
            staging.frame_set(original_scene.frame_current, subframe=original_scene.frame_subframe)
            graph = context.evaluated_depsgraph_get()
            # Evaluate visible temporary objects so hidden/excluded source meshes
            # still receive their viewport modifier stack.
            for obj, source_name, role in pending:
                data = bpy.data.meshes.new_from_object(
                    obj.evaluated_get(graph), preserve_all_data_layers=True, depsgraph=graph)
                temporary_meshes.append(data)
                if not data.polygons:
                    raise ValueError("Evaluated mesh is empty: " + source_name)
                if role == 'Low':
                    uv = data.uv_layers.active
                    if uv is None:
                        raise ValueError("Evaluated low mesh has no UV: " + source_name)
                    for face in data.polygons:
                        uv_face_tile([tuple(uv.data[i].uv) for i in face.loop_indices])
                    active_name = uv.name
                    while data.uv_layers.find(active_name) > 0:
                        data.uv_layers.remove(data.uv_layers[0])
                obj.modifiers.clear()
                obj.data = data
            filename = group['file']
            result = bpy.ops.export_scene.fbx(
                filepath=str(output / filename), use_selection=False,
                use_visible=False, object_types={'MESH'}, use_mesh_modifiers=False,
                bake_anim=False, add_leaf_bones=False, use_triangles=True,
                axis_forward='-Z', axis_up='Y', path_mode='AUTO')
            if 'FINISHED' not in result or not (output / filename).is_file():
                raise RuntimeError("FBX export failed: " + filename)
            context.window.scene = original_scene
            for obj in temporary_objects:
                bpy.data.objects.remove(obj, do_unlink=True)
            temporary_objects.clear()
            for data in temporary_meshes:
                bpy.data.meshes.remove(data)
            temporary_meshes.clear()
        (output / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
        (output / 'Setup_Toolbag5.py').write_text(TOOLBAG_SETUP_SCRIPT, encoding='utf-8')
        (output / 'README.txt').write_text(
            'Mesh2Bake / Alexzkh\nLow/High tools & Marmoset workflow\n\n'
            'Export for Marmoset opens Toolbag 5 and runs setup automatically by default.\n'
            'If automatic opening was disabled, run toolbag.exe with the full path to Setup_Toolbag5.py.\n'
            'Manual alternative: drag Setup_Toolbag5.py into Toolbag, then choose\n'
            'Edit > Plugins > Setup_Toolbag5.\n'
            'Use an empty scene. The script adds one bake project; it does not clear your scene.\n'
            'It saves Finish_Bake.tbscene in this folder. Keep the FBX files next to it.\n'
            'One Bake Project for all parts; one FBX per part. UDIMs remain in the UV coordinates.\n'
            'Update Marmoset rewrites the same FBX files; it never replaces the tbscene.\n'
            'Enable Auto-Reload in the Bake Project Quick Loader, then return to Toolbag to refresh.\n'
            'UV coordinates and world transforms are preserved; evaluated meshes are triangulated.\n'
            'Resolution: ' + str(resolution) + '. Review output maps and cage distances before baking.\n'
            'Baking is not started automatically. manifest.json maps export names to source objects.\n',
            encoding='utf-8')
        return output
    except Exception:
        (output / 'EXPORT_FAILED.txt').write_text('Export incomplete. Do not use this package.\n', encoding='utf-8')
        raise
    finally:
        context.window.scene = original_scene
        for obj in temporary_objects:
            bpy.data.objects.remove(obj, do_unlink=True)
        for data in temporary_meshes:
            bpy.data.meshes.remove(data)
        bpy.data.scenes.remove(staging)


def update_marmoset_package(context, directory, selected_only=False):
    output = Path(directory).resolve()
    manifest_path = output / 'manifest.json'
    previous = json.loads(manifest_path.read_text(encoding='utf-8'))
    if previous.get('version') != 2 or previous.get('layout') != 'parts':
        raise ValueError('This is an older UDIM export. Create a new export with version 2.0 first')
    current = collect_marmoset_groups(context.scene)
    stored = {group['name'].casefold(): group for group in previous['groups']}
    if set(stored) != {group['base'].casefold() for group in current}:
        raise ValueError('Part list changed. Restore the original part names or create a new export')
    if selected_only:
        active = context.active_object
        current = [g for g in current if active in g['Low'] or active in g['High']]
        if len(current) != 1:
            raise ValueError('Select a mesh belonging to exactly one Finish part')
    for group in current:
        old = stored[group['base'].casefold()]
        filename = old['file']
        if Path(filename).name != filename or not filename.lower().endswith('.fbx'):
            raise ValueError('Invalid FBX path in export manifest')
        if not (output / filename).is_file():
            raise ValueError('Missing original FBX: ' + filename)
        group['file'], group['alias'] = filename, old['quick_loader']
        group['export_names'] = {(role, item['source']): item['export']
            for role in ('Low', 'High') for item in old[role.lower()]}

    revisions = output / '.updates'
    revisions.mkdir(exist_ok=True)
    revision = revisions / datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    revision.mkdir()
    stage = export_marmoset_package(context, revision, previous['resolution'], prepared_groups=current)
    updated = json.loads((stage / 'manifest.json').read_text(encoding='utf-8'))
    files = [group['file'] for group in updated['groups']]
    for filename in files + ['manifest.json']:
        shutil.copy2(output / filename, revision / filename)
    merged = {g['name'].casefold(): g for g in updated['groups']}
    previous['groups'] = [merged.get(g['name'].casefold(), g) for g in previous['groups']]
    (stage / 'manifest.json').write_text(json.dumps(previous, ensure_ascii=False, indent=2), encoding='utf-8')
    replaced = []
    try:
        for filename in files + ['manifest.json']:
            os.replace(stage / filename, output / filename)
            replaced.append(filename)
    except Exception:
        for filename in reversed(replaced):
            shutil.copy2(revision / filename, output / filename)
        raise
    # Delete only the temporary package created in this revision, keeping old FBXs.
    if stage.resolve().parent == revision.resolve():
        shutil.rmtree(stage)
    return len(files)


class LOWHIGH_OT_project_path(bpy.types.Operator):
    bl_idname = 'object.low_high_project_path'
    bl_label = 'Marmoset Project Path'
    bl_description = 'View, open or change the export folder used by Update Marmoset'
    bl_options = {'REGISTER', 'UNDO'}

    directory: StringProperty(name='Project folder', subtype='DIR_PATH')

    def invoke(self, context, event):
        self.directory = context.scene.get('low_high_export_dir', '')
        return context.window_manager.invoke_props_dialog(self, width=480)

    def draw(self, context):
        layout = self.layout
        layout.prop(self, 'directory')
        path = Path(bpy.path.abspath(self.directory)) if self.directory.strip() else None
        row = layout.row()
        row.enabled = path is not None and path.is_dir()
        row.operator('wm.path_open', text='Open Folder', icon='FILE_FOLDER').filepath = str(path or '')
        layout.separator(factor=0.5)
        layout.label(text='Choose the export folder containing manifest.json.', icon='INFO')
        layout.label(text='Changes the link only; existing files are not moved.')
        layout.label(text='Save your .blend to remember the selected folder.')

    def execute(self, context):
        try:
            if not self.directory.strip():
                raise ValueError('Choose a Marmoset export folder')
            path = Path(bpy.path.abspath(self.directory)).resolve()
            if not path.is_dir():
                raise ValueError('Folder does not exist: ' + str(path))
            manifest = path / 'manifest.json'
            if not manifest.is_file():
                raise ValueError('No manifest.json. Choose a Mesh2Bake export folder')
            data = json.loads(manifest.read_text(encoding='utf-8'))
            if not isinstance(data, dict) or data.get('version') != 2 or data.get('layout') != 'parts':
                raise ValueError('This export uses an older layout. Create a new parts export first')
        except (ValueError, OSError) as exc:
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}
        context.scene['low_high_export_dir'] = str(path)
        self.report({'INFO'}, 'Marmoset project folder: %s' % path)
        return {'FINISHED'}


class LOWHIGH_OT_update_marmoset(bpy.types.Operator):
    bl_idname = 'object.low_high_update_marmoset'
    bl_label = 'Update Marmoset'
    bl_description = 'Update existing FBX files without recreating the Toolbag scene; then switch to Toolbag'

    directory: StringProperty(name='Existing Marmoset export folder', subtype='DIR_PATH')
    selected_only: BoolProperty(name='Selected part only', default=False)

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'

    def invoke(self, context, event):
        self.directory = context.scene.get('low_high_export_dir', '')
        if self.directory and (Path(self.directory) / 'manifest.json').is_file():
            return self.execute(context)
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}

    def execute(self, context):
        try:
            directory = bpy.path.abspath(self.directory)
            count = update_marmoset_package(context, directory, self.selected_only)
            context.scene['low_high_export_dir'] = str(Path(directory).resolve())
        except Exception as exc:
            if isinstance(exc, FinishValidationError):
                try:
                    focus_finish_problem(context, exc.obj)
                except (RuntimeError, TypeError, AttributeError):
                    pass
            self.report({'ERROR'}, 'Update failed: %s' % exc)
            return {'CANCELLED'}
        self.report({'INFO'}, 'Updated %d part files. Switch to Toolbag with Auto-Reload enabled' % count)
        return {'FINISHED'}


class LOWHIGH_OT_export_marmoset(bpy.types.Operator):
    bl_idname = 'object.low_high_export_marmoset'
    bl_label = 'Export for Marmoset'
    bl_description = 'Export Finish as FBX files and a Toolbag 5 bake project setup script'

    directory: StringProperty(name='Export folder', subtype='DIR_PATH')
    resolution: EnumProperty(name='Texture resolution', default='2048', items=[
        (str(size), str(size), '') for size in (512, 1024, 2048, 4096, 8192)])
    open_toolbag: BoolProperty(name='Open Toolbag and build project', default=True,
        description='Launch Toolbag 5 and run setup automatically after exporting')
    toolbag_path: StringProperty(name='Toolbag executable', subtype='FILE_PATH',
        default='C:/Program Files/Marmoset/Toolbag 5/toolbag.exe')

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'

    def invoke(self, context, event):
        if not self.directory:
            self.directory = str(Path(bpy.data.filepath).parent) if bpy.data.filepath else str(Path.home())
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}

    def draw(self, context):
        self.layout.prop(self, 'resolution')
        self.layout.prop(self, 'open_toolbag')
        if self.open_toolbag:
            self.layout.prop(self, 'toolbag_path')

    def execute(self, context):
        if not self.directory:
            self.report({'ERROR'}, 'Choose an export folder')
            return {'CANCELLED'}
        try:
            output = export_marmoset_package(context, bpy.path.abspath(self.directory), int(self.resolution))
            context.scene['low_high_export_dir'] = str(output.resolve())
        except Exception as exc:
            if isinstance(exc, FinishValidationError):
                try:
                    focus_finish_problem(context, exc.obj)
                except (RuntimeError, TypeError, AttributeError):
                    pass
            self.report({'ERROR'}, 'Marmoset export failed: %s' % exc)
            return {'CANCELLED'}
        if self.open_toolbag:
            try:
                subprocess.Popen([bpy.path.abspath(self.toolbag_path), str(output / 'Setup_Toolbag5.py')])
            except OSError as exc:
                self.report({'WARNING'}, 'Export saved, but Toolbag did not open: %s' % exc)
                return {'FINISHED'}
        if self.open_toolbag:
            self.report({'INFO'}, 'Export saved; Toolbag launched with automatic setup: %s' % output)
        else:
            self.report({'INFO'}, 'Export saved: %s (automatic Toolbag opening disabled)' % output)
        return {'FINISHED'}


class LOWHIGH_OT_show(bpy.types.Operator):
    bl_idname = "object.low_high_show"
    bl_label = "Show Mesh Tag"
    bl_description = "Show matching meshes and hide all other meshes in the current view layer"
    bl_options = {'REGISTER', 'UNDO'}

    suffix: EnumProperty(items=[('low', 'Low', 'Show low meshes'),
                                ('high', 'High', 'Show high meshes'),
                                ('both', 'Both', 'Show both groups of the dominant naming system'),
                                ('all', 'All', 'Show every mesh regardless of its name')])

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'

    def execute(self, context):
        view_layer = context.view_layer
        meshes = [obj for obj in view_layer.objects if obj.type == 'MESH']
        system, counts = detect_naming_system(obj.name for obj in meshes)
        if self.suffix != 'all' and not any(counts):
            self.report({'WARNING'}, "No low/high or LP/HP mesh tags in this view layer")
            return {'CANCELLED'}
        matching = [obj for obj in meshes if matches_mode(obj.name, self.suffix, system)]

        collections = {col.as_pointer() for obj in matching for col in obj.users_collection}
        reveal_collections(view_layer.layer_collection, collections)
        for obj in meshes:
            show = matches_mode(obj.name, self.suffix, system)
            if show:
                obj.hide_viewport = False
            obj.hide_set(not show, view_layer=view_layer)

        for area in context.screen.areas:
            if area.type == 'VIEW_3D':
                area.tag_redraw()
        self.report({'INFO'}, "Showing %d meshes (%s; %s/%s)" %
                    (len(matching), self.suffix, *system))
        context.view_layer['low_high_filter'] = self.suffix
        return {'FINISHED'}


class LOWHIGH_OT_same_collection(bpy.types.Operator):
    bl_idname = "object.low_high_same_collection"
    bl_label = "Show Same Collection"
    bl_description = ("Show all meshes directly linked to the active mesh's collections, "
                      "including hidden meshes, and hide other meshes")
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        active = context.active_object
        return (context.mode == 'OBJECT' and active is not None
                and active.type == 'MESH' and active.select_get())

    def execute(self, context):
        active = context.active_object
        targets = {col.as_pointer() for col in active.users_collection}
        if not targets:
            self.report({'WARNING'}, "Active mesh has no collection")
            return {'CANCELLED'}

        view_layer = context.view_layer
        meshes = [obj for obj in view_layer.objects if obj.type == 'MESH']
        matching = {
            obj.as_pointer() for obj in meshes
            if any(col.as_pointer() in targets for col in obj.users_collection)
        }
        reveal_collections(view_layer.layer_collection, targets)
        for obj in meshes:
            show = obj.as_pointer() in matching
            if show:
                obj.hide_viewport = False
            obj.hide_set(not show, view_layer=view_layer)

        for area in context.screen.areas:
            if area.type == 'VIEW_3D':
                area.tag_redraw()
        self.report({'INFO'}, "Showing %d meshes in active mesh collections" % len(matching))
        return {'FINISHED'}


class LOWHIGH_OT_show_pair(bpy.types.Operator):
    bl_idname = "object.low_high_show_pair"
    bl_label = "Show Low/High Pair"
    bl_description = "Show a high mesh and all matching low parts, using low/high or LP/HP tags"
    bl_options = {'REGISTER', 'UNDO'}

    @classmethod
    def poll(cls, context):
        return LOWHIGH_OT_same_collection.poll(context)

    def execute(self, context):
        active = context.active_object
        if paired_name(active.name) is None:
            self.report({'WARNING'}, "Active mesh must have exactly one low/high or LP/HP tag")
            return {'CANCELLED'}
        view_layer = context.view_layer
        meshes = [obj for obj in view_layer.objects if obj.type == 'MESH']
        group = set(find_pair_group(active.name, (obj.name for obj in meshes)))
        if not group:
            self.report({'WARNING'}, "No matching low/high group, or high name is ambiguous")
            return {'CANCELLED'}

        pair = [obj for obj in meshes if obj.name in group]
        targets = {col.as_pointer() for obj in pair for col in obj.users_collection}
        reveal_collections(view_layer.layer_collection, targets)
        matching = {obj.as_pointer() for obj in pair}
        for obj in meshes:
            show = obj.as_pointer() in matching
            if show:
                obj.hide_viewport = False
            obj.hide_set(not show, view_layer=view_layer)
        for area in context.screen.areas:
            if area.type == 'VIEW_3D':
                area.tag_redraw()
        self.report({'INFO'}, "Showing high/low group: %d meshes" % len(pair))
        return {'FINISHED'}


def panel_mesh_state(context):
    meshes = [obj for obj in context.view_layer.objects if obj.type == 'MESH']
    system, _ = detect_naming_system(obj.name for obj in meshes)
    visible = {obj.as_pointer() for obj in meshes if obj.visible_get(
        view_layer=context.view_layer, viewport=context.space_data)}
    sets = {mode: {obj.as_pointer() for obj in meshes if matches_mode(obj.name, mode, system)}
            for mode in ('low', 'high', 'both', 'all')}
    # Prefer the user's last filter when several filters have the same result.
    preferred = context.view_layer.get('low_high_filter', 'all')
    order = [preferred] + [m for m in ('all', 'both', 'low', 'high') if m != preferred]
    active = next((m for m in order if m in sets and visible and visible == sets[m]), None)
    return meshes, system, visible, sets, active


def finish_collection(context):
    return next((col for col in context.scene.collection.children_recursive if col.name == 'Finish'), None)


class LOWHIGH_PT_panel(bpy.types.Panel):
    bl_label = 'Mesh2Bake'
    bl_idname = 'LOWHIGH_PT_panel'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Mesh2Bake'

    def draw(self, context):
        layout = self.layout
        row = layout.row(align=True)
        row.label(text='Mesh & bake workflow', icon_value=custom_icon('brand'))
        version = row.row()
        version.alignment = 'RIGHT'
        version.enabled = False
        version.label(text='2.1.3')
        if context.mode != 'OBJECT':
            box = layout.box()
            box.label(text='Switch to Object Mode', icon='INFO')


class LOWHIGH_PT_visibility(bpy.types.Panel):
    bl_label = 'Visibility'
    bl_idname = 'LOWHIGH_PT_visibility'
    bl_parent_id = 'LOWHIGH_PT_panel'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Mesh2Bake'
    bl_order = 0

    def draw(self, context):
        layout = self.layout
        meshes, system, visible, sets, active = panel_mesh_state(context)
        column = layout.column(align=True)
        row = column.row(align=True)
        row.scale_y = 1.9
        for mode, title in (('low', 'Low'), ('high', 'High')):
            row.operator('object.low_high_show', text='%s (%d)' % (title, len(sets[mode])),
                         icon_value=custom_icon(mode), depress=active == mode).suffix = mode
        row = column.row(align=True)
        row.scale_y = 1.5
        for mode, title in (('both', 'Both Groups'), ('all', 'All Meshes')):
            row.operator('object.low_high_show', text=title, icon_value=custom_icon(mode),
                         depress=active == mode).suffix = mode
        layout.separator(factor=0.4)
        row = layout.row()
        row.enabled = False
        row.label(text='%d / %d visible' % (len(visible), len(meshes)))
        right = row.row()
        right.alignment = 'RIGHT'
        right.label(text='%s / %s' % tuple(tag.upper() for tag in system))


class LOWHIGH_PT_selection(bpy.types.Panel):
    bl_label = 'Selected Mesh'
    bl_idname = 'LOWHIGH_PT_selection'
    bl_parent_id = 'LOWHIGH_PT_panel'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Mesh2Bake'
    bl_order = 1

    def draw(self, context):
        layout = self.layout
        valid = LOWHIGH_OT_same_collection.poll(context)
        row = layout.row()
        row.enabled = False
        name = context.active_object.name if valid else 'Select a mesh to begin'
        row.label(text=name, icon='MESH_DATA' if valid else 'INFO')
        column = layout.column(align=True)
        column.enabled = valid
        row = column.row()
        row.scale_y = 1.45
        row.operator('object.low_high_show_pair', text='Show Pair', icon_value=custom_icon('pair'))
        row = column.row()
        row.scale_y = 1.45
        row.operator('object.low_high_same_collection', text='Same Collection',
                     icon_value=custom_icon('collection'))


class LOWHIGH_PT_bake(bpy.types.Panel):
    bl_label = 'Finish & Bake'
    bl_idname = 'LOWHIGH_PT_bake'
    bl_parent_id = 'LOWHIGH_PT_panel'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Mesh2Bake'
    bl_order = 2

    def draw(self, context):
        layout = self.layout
        root = finish_collection(context)
        box = layout.box()
        row = box.row()
        row.scale_y = 1.55
        row.operator('object.low_high_build_finish', text='Rebuild Finish' if root else 'Build Finish',
                     icon_value=custom_icon('finish'))
        row = box.row()
        row.enabled = False
        row.label(text='A backup is saved before moving meshes', icon='FILE_BLEND')

        box = layout.box()
        row = box.row()
        row.enabled = root is not None
        row.scale_y = 1.65
        row.operator('object.low_high_export_marmoset', text='Export for Marmoset',
                     icon_value=custom_icon('export'))
        status = box.row()
        status.enabled = False
        status.label(text='One project / groups by part' if root else 'Build Finish to prepare your parts')

        box = layout.box()
        column = box.column(align=True)
        column.enabled = root is not None
        row = column.row()
        row.scale_y = 1.5
        row.operator('object.low_high_update_marmoset', text='Update Marmoset',
                     icon_value=custom_icon('update'))
        row = column.row()
        row.enabled = LOWHIGH_OT_same_collection.poll(context)
        row.scale_y = 1.35
        row.operator('object.low_high_update_marmoset', text='Update Selected Part',
                     icon_value=custom_icon('pair')).selected_only = True
        path = context.scene.get('low_high_export_dir', '')
        linked = bool(path and (Path(path) / 'manifest.json').is_file())
        status = box.row()
        status.enabled = False
        status.label(text='Export linked / ready to update' if linked else 'Choose an existing export when updating',
                     icon='LINKED' if linked else 'INFO')
        row = box.row()
        row.scale_y = 1.25
        row.operator('object.low_high_project_path', text='Project Path', icon='FILE_FOLDER')
        layout.separator(factor=0.3)
        footer = layout.row()
        footer.enabled = False
        footer.alignment = 'RIGHT'
        footer.label(text='by Alexzkh')


classes = (LOWHIGH_OT_show, LOWHIGH_OT_same_collection,
           LOWHIGH_OT_show_pair, LOWHIGH_OT_build_finish,
           LOWHIGH_OT_export_marmoset, LOWHIGH_OT_update_marmoset,
           LOWHIGH_OT_project_path, LOWHIGH_PT_panel,
           LOWHIGH_PT_visibility, LOWHIGH_PT_selection, LOWHIGH_PT_bake)


def register():
    load_custom_icons()
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    unload_custom_icons()


if __name__ == "__main__":
    register()
