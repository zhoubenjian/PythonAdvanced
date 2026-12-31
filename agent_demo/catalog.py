"""从项目内的 SKILL.md 发现技能，选择后才把对应正文交给决策器。"""

from dataclasses import dataclass
from pathlib import Path

import yaml


SKILLS_DIR = Path(__file__).parent / "skills"


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    keywords: tuple[str, ...]
    path: Path

    def instructions(self) -> str:
        return self.path.read_text(encoding="utf-8").split("\n---\n", 1)[1].strip()


def discover(root: Path = SKILLS_DIR) -> list[Skill]:
    """只解析本练习约定的 YAML 头。keywords 是本项目的路由配置。"""
    skills = []
    for path in sorted(root.glob("*/SKILL.md")):
        with path.open(encoding="utf-8") as stream:
            if stream.readline().strip() != "---":
                raise ValueError(f"{path} 缺少 YAML 起始行")
            lines = []
            for line in stream:
                if line.strip() == "---":
                    break
                lines.append(line)
            else:
                raise ValueError(f"{path} 缺少 YAML 结束行")

        header = yaml.safe_load("".join(lines))
        if not isinstance(header, dict) or header.get("name") != path.parent.name:
            raise ValueError(f"{path} 的 name 必须与目录名一致")
        desc = header.get("description")
        meta = header.get("metadata")
        words = meta.get("keywords") if isinstance(meta, dict) else None
        if not isinstance(desc, str) or not desc.strip() or not isinstance(words, str):
            raise ValueError(f"{path} 需要 description 和 metadata.keywords")
        keys = tuple(k.strip().casefold() for k in words.split("|") if k.strip())
        if not keys:
            raise ValueError(f"{path} 缺少路由关键词")
        skills.append(Skill(header["name"], desc.strip(), keys, path))
    return skills


def match_skills(question: str, skills: list[Skill]) -> list[Skill]:
    """保留全部候选。多意图时由应用请求澄清，避免按文件顺序随意选一个。"""
    text = question.casefold()
    return [s for s in skills if any(k in text for k in s.keywords)]
