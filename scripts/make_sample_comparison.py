#!/usr/bin/env python3
"""Build A/B DOCX samples for the CJLU thesis template workflow."""

from __future__ import annotations

import argparse
import copy
import json
import re
import shutil
import zipfile
from pathlib import Path

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
NS = {"w": W, "r": R}


def qn(ns: str, name: str) -> str:
    uri = {"w": W, "r": R}[ns]
    return f"{{{uri}}}{name}"


def read_xml(zf: zipfile.ZipFile, path: str) -> etree._Element | None:
    try:
        return etree.fromstring(zf.read(path))
    except KeyError:
        return None


def paragraph_text(node: etree._Element) -> str:
    return "".join(node.xpath(".//w:t/text()", namespaces=NS)).strip()


def style_name_map(styles_root: etree._Element | None) -> tuple[dict[str, str], dict[str, str]]:
    id_to_name: dict[str, str] = {}
    name_to_id: dict[str, str] = {}
    if styles_root is None:
        return id_to_name, name_to_id
    for style in styles_root.xpath("./w:style", namespaces=NS):
        style_id = style.get(qn("w", "styleId"))
        name_node = style.find("w:name", namespaces=NS)
        name = name_node.get(qn("w", "val")) if name_node is not None else None
        if style_id and name:
            id_to_name[style_id] = name
            name_to_id[name] = style_id
    return id_to_name, name_to_id


def choose_sample_blocks(source_doc: etree._Element) -> tuple[list[etree._Element], dict[str, int | str]]:
    body = source_doc.find("w:body", namespaces=NS)
    if body is None:
        raise ValueError("source document has no w:body")

    chapter_one_seen = False
    chapter_two_seen = False
    kept: list[etree._Element] = []
    top_level_paragraphs = 0
    tables = 0

    for child in body:
        if child.tag == qn("w", "sectPr"):
            continue
        if child.tag == qn("w", "p"):
            top_level_paragraphs += 1
            text = paragraph_text(child)
            if re.search(r"第[一1]章", text):
                chapter_one_seen = True
            elif chapter_one_seen and re.search(r"第[二2]章", text):
                chapter_two_seen = True
            if chapter_two_seen:
                break
            kept.append(copy.deepcopy(child))
        elif child.tag == qn("w", "tbl"):
            if not chapter_two_seen:
                tables += 1
                kept.append(copy.deepcopy(child))
        else:
            kept.append(copy.deepcopy(child))

    return kept, {
        "top_level_paragraphs_scanned": top_level_paragraphs,
        "sample_blocks": len(kept),
        "sample_tables": tables,
        "sample_scope": "front matter through end of Chapter 1, stopping before Chapter 2",
    }


def final_sectpr(doc_root: etree._Element) -> etree._Element | None:
    body = doc_root.find("w:body", namespaces=NS)
    if body is None:
        return None
    sect = body.find("w:sectPr", namespaces=NS)
    return copy.deepcopy(sect) if sect is not None else None


def replace_body(doc_root: etree._Element, blocks: list[etree._Element], sectpr: etree._Element | None) -> etree._Element:
    root = copy.deepcopy(doc_root)
    body = root.find("w:body", namespaces=NS)
    if body is None:
        raise ValueError("target document has no w:body")
    for child in list(body):
        body.remove(child)
    for block in blocks:
        body.append(copy.deepcopy(block))
    if sectpr is not None:
        body.append(copy.deepcopy(sectpr))
    return root


def remap_styles(blocks: list[etree._Element], source_styles: etree._Element | None, target_styles: etree._Element | None) -> dict[str, str]:
    source_id_to_name, _ = style_name_map(source_styles)
    _, target_name_to_id = style_name_map(target_styles)
    aliases = {
        "Thesis Heading 1": "Heading",
        "Thesis Heading 2": "heading 2",
        "Thesis Heading 3": "heading 3",
        "Thesis Heading 4": "heading 4",
    }
    replacements: dict[str, str] = {}
    for block in blocks:
        for style_node in block.xpath(".//w:pStyle | .//w:rStyle", namespaces=NS):
            old_id = style_node.get(qn("w", "val"))
            if not old_id:
                continue
            source_name = source_id_to_name.get(old_id)
            target_name = aliases.get(source_name or "", source_name)
            new_id = target_name_to_id.get(target_name or "")
            if new_id:
                style_node.set(qn("w", "val"), new_id)
                if old_id != new_id:
                    replacements[old_id] = new_id
    return replacements


def relationship_ids(blocks: list[etree._Element]) -> set[str]:
    ids: set[str] = set()
    for block in blocks:
        for node in block.iter():
            for attr_name, value in node.attrib.items():
                if attr_name in {qn("r", "id"), qn("r", "embed"), qn("r", "link")}:
                    ids.add(value)
    return ids


def merge_relationships(
    source_zip: zipfile.ZipFile,
    target_zip: zipfile.ZipFile,
    output_entries: dict[str, bytes],
    blocks: list[etree._Element],
) -> tuple[etree._Element | None, dict[str, str]]:
    source_rels = read_xml(source_zip, "word/_rels/document.xml.rels")
    target_rels = read_xml(target_zip, "word/_rels/document.xml.rels")
    if source_rels is None or target_rels is None:
        return target_rels, {}

    needed = relationship_ids(blocks)
    if not needed:
        return target_rels, {}

    source_by_id = {rel.get("Id"): rel for rel in source_rels.findall(f"{{{REL}}}Relationship")}
    existing_ids = {rel.get("Id") for rel in target_rels.findall(f"{{{REL}}}Relationship")}
    existing_targets = {rel.get("Target") for rel in target_rels.findall(f"{{{REL}}}Relationship")}
    remap: dict[str, str] = {}

    next_num = 1

    def next_rid() -> str:
        nonlocal next_num
        while f"rId{next_num}" in existing_ids:
            next_num += 1
        rid = f"rId{next_num}"
        existing_ids.add(rid)
        return rid

    for old_id in sorted(needed):
        source_rel = source_by_id.get(old_id)
        if source_rel is None:
            continue
        new_id = next_rid()
        new_rel = copy.deepcopy(source_rel)
        new_rel.set("Id", new_id)
        target = new_rel.get("Target")
        mode = new_rel.get("TargetMode")
        if target and mode != "External":
            source_part = f"word/{target}".replace("word/../", "")
            target_part = source_part
            if target in existing_targets:
                target_path = Path(target)
                stem = target_path.stem
                suffix = target_path.suffix
                parent = str(target_path.parent)
                target = f"{parent}/{stem}_{new_id}{suffix}" if parent != "." else f"{stem}_{new_id}{suffix}"
                target_part = f"word/{target}".replace("word/../", "")
                new_rel.set("Target", target)
            try:
                output_entries[target_part] = source_zip.read(source_part)
            except KeyError:
                pass
        target_rels.append(new_rel)
        remap[old_id] = new_id

    if remap:
        for block in blocks:
            for node in block.iter():
                for attr_name in list(node.attrib):
                    if attr_name in {qn("r", "id"), qn("r", "embed"), qn("r", "link")}:
                        old = node.attrib[attr_name]
                        if old in remap:
                            node.attrib[attr_name] = remap[old]
    return target_rels, remap


def write_docx_from_base(
    base_path: Path,
    out_path: Path,
    document_root: etree._Element,
    rels_root: etree._Element | None = None,
    extra_entries: dict[str, bytes] | None = None,
) -> None:
    extra_entries = extra_entries or {}
    with zipfile.ZipFile(base_path) as zin, zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            name = info.filename
            if name == "word/document.xml":
                data = etree.tostring(document_root, xml_declaration=True, encoding="UTF-8", standalone="yes")
            elif name == "word/_rels/document.xml.rels" and rels_root is not None:
                data = etree.tostring(rels_root, xml_declaration=True, encoding="UTF-8", standalone="yes")
            elif name in extra_entries:
                data = extra_entries[name]
            else:
                data = zin.read(name)
            zout.writestr(info, data)
        base_names = set(zin.namelist())
        for name, data in extra_entries.items():
            if name not in base_names:
                zout.writestr(name, data)


def main() -> int:
    parser = argparse.ArgumentParser(description="Create A/B DOCX comparison samples.")
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--template-docx", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--stamp", required=True)
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    out_a = args.output_dir / f"A_模板底稿迁移小样_{args.stamp}.docx"
    out_b = args.output_dir / f"B_原稿副本套格式小样_{args.stamp}.docx"

    with zipfile.ZipFile(args.source) as source_zip, zipfile.ZipFile(args.template_docx) as template_zip:
        source_doc = read_xml(source_zip, "word/document.xml")
        template_doc = read_xml(template_zip, "word/document.xml")
        if source_doc is None or template_doc is None:
            raise ValueError("source or template is missing word/document.xml")
        sample_blocks, sample_meta = choose_sample_blocks(source_doc)

        source_subset_doc = replace_body(source_doc, sample_blocks, final_sectpr(source_doc))
        write_docx_from_base(args.source, out_b, source_subset_doc)

        template_blocks = [copy.deepcopy(block) for block in sample_blocks]
        style_replacements = remap_styles(
            template_blocks,
            read_xml(source_zip, "word/styles.xml"),
            read_xml(template_zip, "word/styles.xml"),
        )
        extra_entries: dict[str, bytes] = {}
        rels_root, rel_replacements = merge_relationships(source_zip, template_zip, extra_entries, template_blocks)
        template_sample_doc = replace_body(template_doc, template_blocks, final_sectpr(template_doc))
        write_docx_from_base(args.template_docx, out_a, template_sample_doc, rels_root, extra_entries)

    meta = {
        "source": str(args.source),
        "template_docx": str(args.template_docx),
        "approach_a": str(out_a),
        "approach_b": str(out_b),
        "sample": sample_meta,
        "style_replacements_for_a": style_replacements,
        "relationship_replacements_for_a": rel_replacements,
    }
    (args.output_dir / f"sample_generation_{args.stamp}.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
