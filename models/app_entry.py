from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class AppEntry:
    id: str
    name: str
    exe_path: str
    working_dir: str = ""
    args: str = ""
    category: str = "未分类"
    tags: list[str] = field(default_factory=list)
    favorite: bool = False
    summary: str = ""
    description: str = ""
    icon: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "AppEntry":
        exe_path = str(data.get("exe_path") or data.get("path") or "")
        return cls(
            id=str(data.get("id", "")),
            name=str(data.get("name", "")),
            exe_path=exe_path,
            working_dir=str(data.get("working_dir", "")),
            args=str(data.get("args", "")),
            category=str(data.get("category", "未分类") or "未分类"),
            tags=[str(tag) for tag in data.get("tags", [])],
            favorite=bool(data.get("favorite", False)),
            summary=str(data.get("summary", "")),
            description=str(data.get("description", "")),
            icon=str(data.get("icon", "")),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "exe_path": self.exe_path,
            "working_dir": self.working_dir,
            "args": self.args,
            "category": self.category,
            "tags": self.tags,
            "favorite": self.favorite,
            "summary": self.summary,
            "description": self.description,
            "icon": self.icon,
        }

    def with_defaults(self) -> "AppEntry":
        tags = [tag.strip() for tag in self.tags if tag.strip()]
        return AppEntry(
            id=self.id.strip(),
            name=self.name.strip(),
            exe_path=self.exe_path.strip(),
            working_dir=self.working_dir.strip(),
            args=self.args.strip(),
            category=self.category.strip() or "未分类",
            tags=tags,
            favorite=self.favorite,
            summary=self.summary.strip(),
            description=self.description.strip(),
            icon=self.icon.strip(),
        )

    def copy_with(self, **changes) -> "AppEntry":
        data = self.to_dict()
        data.update(changes)
        return AppEntry.from_dict(data)

    def matches(self, query: str) -> bool:
        haystacks = [
            self.name.lower(),
            self.exe_path.lower(),
            self.category.lower(),
            " ".join(self.tags).lower(),
            self.summary.lower(),
            self.description.lower(),
        ]
        return any(query in value for value in haystacks)
