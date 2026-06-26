from __future__ import annotations

from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any


class MaterialKind(str, Enum):
    TEXT = "text"
    BILINOTE = "bilinote"
    XHS = "xhs"


class EntryKind(str, Enum):
    OVERVIEW = "overview"
    SEGMENT = "segment"
    FACT = "fact"
    DISCUSSION_HOOK = "discussion_hook"


@dataclass(slots=True)
class Material:
    id: str
    kind: MaterialKind
    title: str
    raw_text: str
    source_path: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["kind"] = self.kind.value
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Material":
        return cls(
            id=data["id"],
            kind=MaterialKind(data["kind"]),
            title=data["title"],
            raw_text=data.get("raw_text", ""),
            source_path=data.get("source_path"),
            metadata=dict(data.get("metadata", {})),
            created_at=data.get("created_at", ""),
        )


@dataclass(slots=True)
class DocumentSection:
    title: str
    body: str
    kind: EntryKind = EntryKind.SEGMENT
    timestamp: str | None = None
    level: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["kind"] = self.kind.value
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DocumentSection":
        return cls(
            title=data["title"],
            body=data.get("body", ""),
            kind=EntryKind(data.get("kind", EntryKind.SEGMENT.value)),
            timestamp=data.get("timestamp"),
            level=int(data.get("level", 0)),
            metadata=dict(data.get("metadata", {})),
        )


@dataclass(slots=True)
class Document:
    id: str
    material_id: str
    title: str
    kind: MaterialKind
    summary: str
    sections: list[DocumentSection] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "material_id": self.material_id,
            "title": self.title,
            "kind": self.kind.value,
            "summary": self.summary,
            "sections": [section.to_dict() for section in self.sections],
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Document":
        return cls(
            id=data["id"],
            material_id=data["material_id"],
            title=data["title"],
            kind=MaterialKind(data["kind"]),
            summary=data.get("summary", ""),
            sections=[DocumentSection.from_dict(item) for item in data.get("sections", [])],
            metadata=dict(data.get("metadata", {})),
        )


@dataclass(slots=True)
class WorldbookEntry:
    uid: int
    key: list[str]
    keysecondary: list[str]
    comment: str
    content: str
    kind: EntryKind
    constant: bool = False
    selective: bool = True
    selectiveLogic: int = 0
    addMemo: bool = True
    order: int = 100
    position: int = 0
    disable: bool = False
    excludeRecursion: bool = False
    preventRecursion: bool = False
    delayUntilRecursion: bool = False
    probability: int = 100
    useProbability: bool = True
    depth: int = 4
    group: str = ""
    groupOverride: bool = False
    groupWeight: int = 100
    scanDepth: int | None = None
    caseSensitive: bool | None = None
    matchWholeWords: bool | None = None
    useGroupScoring: bool | None = None
    automationId: str = ""
    role: str | None = None
    sticky: int = 0
    cooldown: int = 0
    delay: int = 0
    displayIndex: int = 0
    source_document_id: str = ""

    def to_worldinfo_record(self) -> dict[str, Any]:
        return {
            "uid": self.uid,
            "key": self.key,
            "keysecondary": self.keysecondary,
            "comment": self.comment,
            "content": self.content,
            "constant": self.constant,
            "vectorized": False,
            "selective": self.selective,
            "selectiveLogic": self.selectiveLogic,
            "addMemo": self.addMemo,
            "order": self.order,
            "position": self.position,
            "disable": self.disable,
            "excludeRecursion": self.excludeRecursion,
            "preventRecursion": self.preventRecursion,
            "delayUntilRecursion": self.delayUntilRecursion,
            "probability": self.probability,
            "useProbability": self.useProbability,
            "depth": self.depth,
            "group": self.group,
            "groupOverride": self.groupOverride,
            "groupWeight": self.groupWeight,
            "scanDepth": self.scanDepth,
            "caseSensitive": self.caseSensitive,
            "matchWholeWords": self.matchWholeWords,
            "useGroupScoring": self.useGroupScoring,
            "automationId": self.automationId,
            "role": self.role,
            "sticky": self.sticky,
            "cooldown": self.cooldown,
            "delay": self.delay,
            "displayIndex": self.displayIndex,
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "uid": self.uid,
            "key": self.key,
            "keysecondary": self.keysecondary,
            "comment": self.comment,
            "content": self.content,
            "kind": self.kind.value,
            "constant": self.constant,
            "selective": self.selective,
            "selectiveLogic": self.selectiveLogic,
            "addMemo": self.addMemo,
            "order": self.order,
            "position": self.position,
            "disable": self.disable,
            "excludeRecursion": self.excludeRecursion,
            "preventRecursion": self.preventRecursion,
            "delayUntilRecursion": self.delayUntilRecursion,
            "probability": self.probability,
            "useProbability": self.useProbability,
            "depth": self.depth,
            "group": self.group,
            "groupOverride": self.groupOverride,
            "groupWeight": self.groupWeight,
            "scanDepth": self.scanDepth,
            "caseSensitive": self.caseSensitive,
            "matchWholeWords": self.matchWholeWords,
            "useGroupScoring": self.useGroupScoring,
            "automationId": self.automationId,
            "role": self.role,
            "sticky": self.sticky,
            "cooldown": self.cooldown,
            "delay": self.delay,
            "displayIndex": self.displayIndex,
            "source_document_id": self.source_document_id,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "WorldbookEntry":
        return cls(
            uid=int(data["uid"]),
            key=list(data.get("key", [])),
            keysecondary=list(data.get("keysecondary", [])),
            comment=data.get("comment", ""),
            content=data.get("content", ""),
            kind=EntryKind(data.get("kind", EntryKind.SEGMENT.value)),
            constant=bool(data.get("constant", False)),
            selective=bool(data.get("selective", True)),
            selectiveLogic=int(data.get("selectiveLogic", 0)),
            addMemo=bool(data.get("addMemo", True)),
            order=int(data.get("order", 100)),
            position=int(data.get("position", 0)),
            disable=bool(data.get("disable", False)),
            excludeRecursion=bool(data.get("excludeRecursion", False)),
            preventRecursion=bool(data.get("preventRecursion", False)),
            delayUntilRecursion=bool(data.get("delayUntilRecursion", False)),
            probability=int(data.get("probability", 100)),
            useProbability=bool(data.get("useProbability", True)),
            depth=int(data.get("depth", 4)),
            group=data.get("group", ""),
            groupOverride=bool(data.get("groupOverride", False)),
            groupWeight=int(data.get("groupWeight", 100)),
            scanDepth=data.get("scanDepth"),
            caseSensitive=data.get("caseSensitive"),
            matchWholeWords=data.get("matchWholeWords"),
            useGroupScoring=data.get("useGroupScoring"),
            automationId=data.get("automationId", ""),
            role=data.get("role"),
            sticky=int(data.get("sticky", 0)),
            cooldown=int(data.get("cooldown", 0)),
            delay=int(data.get("delay", 0)),
            displayIndex=int(data.get("displayIndex", data.get("uid", 0))),
            source_document_id=data.get("source_document_id", ""),
        )


@dataclass(slots=True)
class Project:
    id: str
    title: str
    description: str = ""
    created_at: str = ""
    updated_at: str = ""
    material_ids: list[str] = field(default_factory=list)
    next_material_index: int = 1
    next_document_index: int = 1
    next_entry_index: int = 1

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Project":
        return cls(
            id=data["id"],
            title=data["title"],
            description=data.get("description", ""),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
            material_ids=list(data.get("material_ids", [])),
            next_material_index=int(data.get("next_material_index", 1)),
            next_document_index=int(data.get("next_document_index", 1)),
            next_entry_index=int(data.get("next_entry_index", 1)),
        )

