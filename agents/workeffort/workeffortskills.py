"""Skill-file middleware for the OFBiz Work Effort domain agent.

Same loader as ``agents/security/securityskills.py``: it resolves the clause file
for the turn (from the orchestrator packet's ``skill_file`` path) and injects its
body into the model's system message. ``WorkEffortSkillMiddleware`` narrows each
subagent to its own clause files so a write clause is never co-loaded with a
closure clause.
"""
import os
import re
import yaml
from fnmatch import fnmatch
from typing import Dict, List, Optional, Any, Union, Awaitable, Callable
from pathlib import Path
from langchain.agents.middleware.types import ModelRequest, ModelResponse
from langchain_core.messages import SystemMessage
from langchain.agents.middleware import AgentMiddleware

#------------------------------------
#Usage exmples 1.Load all skill files (default behavior — unchanged)
# m = WorkEffortSkillMiddleware(skill_directory="./skills")
#------------------------------------

#------------------------------------
#Usage exmples 2. Load an explicit list of file paths
#m = WorkEffortSkillMiddleware(
#    skill_directory="./skills",
#    file_paths=[
#        "./skills/05-work/05.1-work-effort-create.md",
#        "./skills/05-work/05.2-work-effort-assign.md",
#    ],
#)
#------------------------------------

#------------------------------------
#usage example :3. Load by filename patterns (globs)
#m = SkillFileMiddleware(
#    skill_directory="./skills",
#    file_patterns=["05*.md", "*work*.md"],
#)
#------------------------------------

#------------------------------------
# Only the 05.x skills
#m = SkillFileMiddleware(
#    skill_directory="./skills",
#    file_number_ranges=["5"],            # 5.1, 5.2, ...
#)

# Only the 06.1 through 06.2 skills
#m = SkillFileMiddleware(
#    skill_directory="./skills",
#    file_number_ranges=["6.1-6.2"],
#)

# Only the 08.x closure skills
#m = SkillFileMiddleware(
#    skill_directory="./skills",
#    file_number_ranges=["8"],
#)

# Exact match
#m = SkillFileMiddleware(
#    skill_directory="./skills",
#    file_number_ranges=["5.1"],
#)

# Multiple ranges combined
#m = SkillFileMiddleware(
#    skill_directory="./skills",
#    file_number_ranges=["5", "8"],         # all 5.x + all 8.x
#)

# Broad range across chapters
#m = SkillFileMiddleware(
#    skill_directory="./skills",
#    file_number_ranges=["5-8"],            # all 5.x, 6.x, 7.x and 8.x
#)
#------------------------------------



class WorkEffortSkillMiddleware(AgentMiddleware):
    """
    Middleware that loads skill files from attached files with metadata,
    and injects the appropriate skill context into the model call based on skill ID.

    Skill files are expected to have YAML frontmatter with at least:
    - skill_id: unique identifier
    - name: skill name
    - clause: clause reference

    Loading selection options (all optional, evaluated in this order):
      1. `file_paths`         -> explicit list of absolute/relative paths.
      2. `file_patterns`      -> list of glob/fnmatch patterns (e.g. "05*.md", "*identity*").
      3. `file_number_ranges` -> list of numeric-prefix ranges (e.g. ["5.1-5.2", "6", "6.1-6.5"]).
      4. If none supplied      -> load ALL .md files in `skill_directory`.
    """

    def __init__(
        self,
        skill_directory: str,
        default_skill_id: Optional[str] = None,
        file_paths: Optional[List[str]] = None,
        file_patterns: Optional[List[str]] = None,
        file_number_ranges: Optional[List[str]] = None,
        max_files=1
    ):
        """
        Args:
            skill_directory:   Directory containing skill markdown files.
            default_skill_id:  Fallback skill ID when request doesn't specify one.
            file_paths:        Explicit list of file paths to load (overrides others).
            file_patterns:     List of glob patterns matched against filenames
                               (e.g. ["05*.md", "*identity*", "*-price-*.md"]).
            file_number_ranges: List of numeric prefix ranges, inclusive.
                               Examples: "5.1" (exact), "5.1-5.2" (range),
                                         "6" (all 6.x), "6.1-6.5" (range),
                                         "5-6" (all 5.x and 6.x).
        """
        self.skill_directory = Path(skill_directory)
        self.default_skill_id = default_skill_id
        self.file_paths = file_paths
        self.file_patterns = file_patterns
        self.file_number_ranges = file_number_ranges
        self.max_files = max_files
        self._skills: Dict[str, Dict[str, Any]] = {}
        self._load_skills()

    # ------------------------------------------------------------------
    # Selection helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_numeric_prefix(filename: str) -> Optional[str]:
        """
        Extract the numeric prefix from a filename like '06.1-user-security-group.md'
        returns '5.1' (normalised, no leading zeros).
        """
        m = re.match(r"^(\d+(?:\.\d+)*)", filename)
        if not m:
            return None
        # Normalise: strip leading zeros on each segment
        parts = m.group(1).split(".")
        return ".".join(str(int(p)) for p in parts)

    @staticmethod
    def _numeric_in_range(num: str, spec: str) -> bool:
        """
        Check whether `num` (e.g. "5.1", "6", "6.3") matches a range spec.

        spec can be:
          - exact:    "5.1"        -> num == 5.1
          - range:    "5.1-5.2"    -> 5.1 <= num <= 5.2
          - prefix:   "6"          -> matches 6, 6.1, 6.2, ...
          - prefix range: "5-6"    -> matches 5, 5.1, ..., 6.5
        """
        spec = spec.strip()

        # Range form "a-b"
        if "-" in spec:
            lo, hi = [s.strip() for s in spec.split("-", 1)]
            lo_key = WorkEffortSkillMiddleware._numeric_sort_key(lo)
            hi_key = WorkEffortSkillMiddleware._numeric_sort_key(hi)
            n_key = WorkEffortSkillMiddleware._numeric_sort_key(num)
            # Upper bound is inclusive on prefix: "5.1-5.2" should include 5.2.x
            return lo_key <= n_key and (
                n_key <= hi_key
                or n_key[: len(hi_key)] == hi_key
            )

        # Bare prefix "6" -> match 6, 6.1, 6.1.x, etc.
        spec_key = WorkEffortSkillMiddleware._numeric_sort_key(spec)
        num_key = WorkEffortSkillMiddleware._numeric_sort_key(num)
        return num_key[: len(spec_key)] == spec_key

    @staticmethod
    def _numeric_sort_key(num: str) -> tuple:
        """Convert '5.1.2' -> (5, 1, 2) for comparability."""
        return tuple(int(p) for p in num.split(".") if p.isdigit())

    # ------------------------------------------------------------------
    # Selection resolution
    # ------------------------------------------------------------------

    def _select_files(self) -> List[Path]:
        """
        Resolve which files to load based on the constructor options.
        Priority: file_paths > file_patterns > file_number_ranges > all .md files.
        """
        all_files = sorted(self.skill_directory.glob("*.md"))
        if not all_files:
            print(f"Warning: No .md files found in {self.skill_directory}")
            return []

        selected: List[Path] = []

        # 1. Explicit file paths
        if self.file_paths:
            for p in self.file_paths:
                path = Path(p)
                if not path.is_absolute():
                    path = self.skill_directory / path.name if (self.skill_directory / p).exists() else path
                    # Try the explicit relative path first, then directory-relative
                    if not path.exists():
                        path = self.skill_directory / p
                if path.exists() and path.suffix == ".md":
                    if path not in selected:
                        selected.append(path)
                else:
                    print(f"Warning: File path not found or not .md: {p}")
            return selected

        # 2. Filename patterns (glob / fnmatch)
        if self.file_patterns:
            for f in all_files:
                for pat in self.file_patterns:
                    if fnmatch(f.name, pat):
                        if f not in selected:
                            selected.append(f)
                        break
            return selected

        # 3. Numeric-prefix ranges
        if self.file_number_ranges:
            for f in all_files:
                num = self._parse_numeric_prefix(f.name)
                if num is None:
                    continue
                for spec in self.file_number_ranges:
                    if self._numeric_in_range(num, spec):
                        if f not in selected:
                            selected.append(f)
                        break
            return selected

        # 4. Load everything
        return all_files

    # ------------------------------------------------------------------
    # File parsing / loading
    # ------------------------------------------------------------------

    def _parse_skill_file(self, file_path: Path) -> Optional[Dict[str, Any]]:
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception as e:
            print(f"Warning: Failed to read {file_path}: {e}")
            return None

        match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", content, re.DOTALL)
        if not match:
            print(f"Warning: No valid frontmatter found in {file_path}")
            return None

        try:
            metadata = yaml.safe_load(match.group(1))
            body = match.group(2).strip()
        except yaml.YAMLError as e:
            print(f"Warning: Invalid YAML in {file_path}: {e}")
            return None

        skill_id = metadata.get("skill_id")
        if not skill_id:
            print(f"Warning: Missing skill_id in {file_path}")
            return None

        return {
            "skill_id": skill_id,
            "metadata": metadata,
            "body": body,
            "source_file": str(file_path),
        }

    def _load_skills(self):
        if not self.skill_directory.exists():
            print(f"Warning: Skill directory {self.skill_directory} does not exist")
            return

        files = self._select_files()
        for file_path in files:
            skill = self._parse_skill_file(file_path)
            if skill:
                self._skills[skill["skill_id"]] = skill
                print(f"Loaded skill: {skill['skill_id']} from {file_path.name}")

        print(f"Total skills loaded: {len(self._skills)}")

    # ------------------------------------------------------------------
    # Context injection
    # ------------------------------------------------------------------

    def _skill_id_for_path(self, path: str) -> Optional[str]:
        """Map a packet `skill_file` path to a loaded skill_id by suffix match."""
        needle = path.replace("\\", "/").lstrip("./")
        for skill_id, skill in self._skills.items():
            source = skill["source_file"].replace("\\", "/")
            if source.endswith(needle) or source.endswith("/" + needle.split("/")[-1]):
                return skill_id
        return None

    def _get_skill_context(self, skill_id: Optional[str]) -> Optional[str]:
        if not skill_id:
            skill_id = self.default_skill_id
        if not skill_id or skill_id not in self._skills:
            return None

        skill = self._skills[skill_id]
        metadata = skill["metadata"]

        return "\n".join([
            f"# Active Skill: {metadata.get('name', skill_id)}",
            f"**Skill ID:** {skill_id}",
            f"**Clause:** {metadata.get('clause', 'N/A')}",
            f"**Domain:** {metadata.get('domain', 'N/A')}",
            f"**Operation:** {metadata.get('operation_type', 'N/A')}",
            "",
            "## Instructions",
            skill["body"],
        ])

    def _apply_skill_to_request(self, request: ModelRequest) -> ModelRequest:
            """Resolve skill_id from runtime context or messages and override system_message."""
            skill_id = None
            if hasattr(request, "runtime") and request.runtime:
                context = getattr(request.runtime, "context", {}) or {}
                skill_id = context.get("skill_id")
    
            if not skill_id:
                for msg in reversed(request.messages):
                    if hasattr(msg, "content") and isinstance(msg.content, str):
                        match = re.search(
                            r"(?:skill_id|skill)\s*[:=]\s*[\"']?([\w\.\-]+)",
                            msg.content,
                            re.IGNORECASE,
                        )
                        if match:
                            skill_id = match.group(1)
                            break

            # The orchestrator packet carries `skill_file` (a path), not a
            # skill_id. Resolve it against the loaded files so the clause body
            # for this turn is actually injected.
            if not skill_id:
                for msg in reversed(request.messages):
                    content = getattr(msg, "content", None)
                    if not isinstance(content, str):
                        continue
                    for path_match in re.finditer(r"[\w./\\\-]+\.md", content):
                        skill_id = self._skill_id_for_path(path_match.group(0))
                        if skill_id:
                            break
                    if skill_id:
                        break
    
            skill_context = self._get_skill_context(skill_id)
            if not skill_context:
                return request
    
            original_system = request.system_message
            if original_system and hasattr(original_system, "content"):
                new_content = (
                    f"{skill_context}\n\n---\n\n"
                    f"## General Agent Instructions\n\n{original_system.content}"
                )
            else:
                new_content = skill_context

    
            return request.override(system_message=SystemMessage(content=new_content))
    
    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        updated_request = self._apply_skill_to_request(request)
        return handler(updated_request)  # <-- MUST have 'return'

    async def awrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], Awaitable[ModelResponse]],
    ) -> ModelResponse:
        updated_request = self._apply_skill_to_request(request)
        return await handler(updated_request)  # <-- MUST have 'return await'
    
    def _select(self, state):
        wanted = state.get("skill_file")          # from RouteDecision
        if wanted:
            return [wanted]
        return [str(f) for f in self._select_files()][: self.max_files]
