# Copyright (c) 2026 Workflow Controller Contributors
#
# Licensed under the MIT License (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://opensource.org/licenses/MIT
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""从旧版快照的显式拓扑标记还原误记为零的当前节点版本。"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any


def legacy_generations(state: Mapping[str, Any], *, strict: bool = False) -> dict[str, int]:
    """仅修正有唯一证据的节点。不能用全图最大版本覆盖沿用的早期结果。"""
    history = state.get("main_topologies")
    if not isinstance(history, Mapping):
        return {}
    nodes = state.get("nodes") or {}
    candidates: dict[str, set[int]] = {}
    for key, shape in history.items():
        if not isinstance(shape, Mapping) or not str(key).isdecimal():
            continue
        marked, ids = shape.get("legacyZeroNodes"), shape.get("nodeIds")
        if not isinstance(marked, list) or not isinstance(ids, list) or int(key) <= 0:
            continue
        for nid in marked:
            if isinstance(nid, str) and nid in ids and nid in nodes and not nodes[nid].get("gen"):
                candidates.setdefault(nid, set()).add(int(key))
    resolved = {}
    retired = state.get("retired_instances") or {}
    for nid, gens in candidates.items():
        if len(gens) != 1 or f"{nid}#0" in retired or f"{nid}#{min(gens)}" in retired:
            if strict:
                raise ValueError(f"无法唯一确定旧节点的版本：{nid}")
            continue
        resolved[nid] = min(gens)
    return resolved
