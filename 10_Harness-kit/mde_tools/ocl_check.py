"""OCL invariant checking for JSON metamodels/models, using BESSER's B-OCL interpreter.

The JSON metamodel and model are converted to B-UML, then each invariant is evaluated.
Known B-OCL 1.0 limits (Dec 2026): no comparison of objects with = / <>, and no enum literals in
expressions (Position::GK). Compare names or ids instead, or check such rules in Alloy.

Requires: pip install besser bocl
"""
from __future__ import annotations

import re

from mde_core import features, load

_TYPES = None


def _types():
    global _TYPES
    if _TYPES is None:
        from besser.BUML.metamodel.structural import StringType, IntegerType, FloatType, BooleanType
        _TYPES = {"String": StringType, "Integer": IntegerType, "Real": FloatType, "Boolean": BooleanType}
    return _TYPES


def to_buml(mm_src):
    from besser.BUML.metamodel.structural import (DomainModel, Class, Property, BinaryAssociation, Multiplicity,
                                                  Enumeration, EnumerationLiteral, Generalization,
                                                  UNLIMITED_MAX_MULTIPLICITY)
    mm = load(mm_src)
    enums = {e: Enumeration(e, literals={EnumerationLiteral(l) for l in lits}) for e, lits in mm.get("enums", {}).items()}
    classes = {}
    for c, spec in mm["classes"].items():
        attrs = {Property(a, enums.get(t) or _types()[t]) for a, t in spec.get("attributes", {}).items()}
        classes[c] = Class(c, attributes=attrs, is_abstract=bool(spec.get("abstract")))
    gens = {Generalization(general=classes[s], specific=classes[c])
            for c, spec in mm["classes"].items() for s in spec.get("super", [])}
    assocs, ends = set(), {}
    for c, spec in mm["classes"].items():
        for r, rs in spec.get("references", {}).items():
            up = UNLIMITED_MAX_MULTIPLICITY if rs.get("upper", 1) == -1 else rs.get("upper", 1)
            fwd = Property(r, classes[rs["type"]], multiplicity=Multiplicity(rs.get("lower", 0), up),
                           is_composite=bool(rs.get("containment")))
            back = Property(f"_{r}_of_{c}", classes[c], multiplicity=Multiplicity(0, UNLIMITED_MAX_MULTIPLICITY))
            a = BinaryAssociation(f"{c}_{r}", ends={fwd, back})
            assocs.add(a)
            ends[(c, r)] = (a, fwd, back)
    dm = DomainModel(mm.get("name", "MM"), types=set(classes.values()) | set(enums.values()),
                     associations=assocs, generalizations=gens)
    return dm, classes, enums, ends


def check_ocl(mm_src, model_src, invariants: list[str]) -> list[dict]:
    """Evaluate invariants written as 'context C inv name: body'. Returns one result per invariant."""
    from besser.BUML.metamodel.object import ObjectModel, Object, AttributeLink, DataValue, Link, LinkEnd
    from besser.BUML.metamodel.structural import Constraint
    from bocl.OCLWrapper import OCLWrapper

    mm, model = load(mm_src), load(model_src)
    dm, classes, enums, ends = to_buml(mm)
    objs = {}
    for o in model["objects"]:
        cls = classes[o["class"]]
        attrs, _ = features(mm, o["class"])
        slots = []
        for a, t in attrs.items():
            if a in o:
                prop = next(p for c in [cls] + list(cls.all_parents()) for p in c.attributes if p.name == a)
                val = next(l for l in enums[t].literals if l.name == o[a]) if t in enums else o[a]
                slots.append(AttributeLink(attribute=prop, value=DataValue(classifier=prop.type, value=val)))
        objs[o["id"]] = Object(name=o["id"], classifier=cls, slots=slots)
    owner_class = {}
    for o in model["objects"]:
        _, refs = features(mm, o["class"])
        for r in refs:
            if r not in o:
                continue
            decl = next(c for c in [o["class"]] + _supers(mm, o["class"]) if r in mm["classes"][c].get("references", {}))
            a, fwd, back = ends[(decl, r)]
            for tid in (o[r] if isinstance(o[r], list) else [o[r]]):
                Link(name=f"{o['id']}_{r}_{tid}", association=a, connections=[
                    LinkEnd(name=fwd.name, association_end=fwd, object=objs[tid]),
                    LinkEnd(name=back.name, association_end=back, object=objs[o["id"]])])
    om = ObjectModel("M", objects=set(objs.values()))
    results = []
    for i, text in enumerate(invariants):
        m = re.match(r"\s*context\s+(\w+)\s+inv\s*(\w*)\s*:", text)
        if not m or m.group(1) not in classes:
            results.append({"invariant": text, "result": "error", "detail": "expected 'context <Class> inv <name>: <expr>'"})
            continue
        name = m.group(2) or f"inv{i}"
        c = Constraint(name, classes[m.group(1)], text, "OCL")
        try:
            ok = OCLWrapper(dm, om).evaluate(c)
            results.append({"invariant": name, "result": "holds" if ok else "VIOLATED"})
        except Exception as exc:  # syntax or unsupported construct
            results.append({"invariant": name, "result": "error", "detail": str(exc)[:200]})
    return results


def _supers(mm, cls):
    from mde_core import all_supers
    return all_supers(mm, cls)
