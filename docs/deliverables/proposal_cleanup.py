"""Preserve template formatting while removing annotation package content."""
from lxml import etree
from pathlib import PurePosixPath
import posixpath
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
MARKERS={'commentRangeStart','commentRangeEnd','commentReference'}
def strip_comments(parts):
    removed={n for n in parts if 'comment' in PurePosixPath(n).name.lower()}
    changes={}
    anchors=0
    for name,data in parts.items():
        if name in removed or not (name.endswith('.xml') or name.endswith('.rels')): continue
        root=etree.fromstring(data)
        dirty=False
        for e in list(root.iter()):
            local=etree.QName(e).localname
            if local in MARKERS:
                e.getparent().remove(e); anchors+=1; dirty=True
            elif name.endswith('.rels') and local=='Relationship':
                target=e.get('Target','')
                base=posixpath.dirname(name).removesuffix('/_rels')
                resolved=posixpath.normpath(posixpath.join(base,target)).lstrip('/')
                if 'comment' in e.get('Type','').lower() or resolved in removed:
                    e.getparent().remove(e); dirty=True
            elif name=='[Content_Types].xml' and local=='Override' and e.get('PartName','').lstrip('/') in removed:
                e.getparent().remove(e); dirty=True
        if dirty: changes[name]=etree.tostring(root,xml_declaration=True,encoding='UTF-8',standalone=True)
    return {n:changes.get(n,b) for n,b in parts.items() if n not in removed}, {'removed_parts':sorted(removed),'edited_parts':sorted(changes),'removed_anchors':anchors}
