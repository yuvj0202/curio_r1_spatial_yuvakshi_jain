import copy
import math
from collections import deque

HEADING_DEG = {"N": 90.0, "E": 0.0, "S": -90.0, "W": 180.0}
OPPOSITE_DIR = {"N": "S", "S": "N", "E": "W", "W": "E"}


def to_world_xy(pose, bearing_deg, distance_m):
    """Detection (relative to the agent) -> world x, y in metres. North = +y, bearing positive = left."""
    a = math.radians(HEADING_DEG[pose["heading"]] + bearing_deg)
    return pose["x"] + distance_m * math.cos(a), pose["y"] + distance_m * math.sin(a)


class WorldModel:
    def __init__(self, color_matching=True):
        self.color_matching = color_matching
        self.snapshots = {}
        self.rooms = {}
        self.connections = {}
        self.objects = {}
        self.events = []
        self._last_location = None
        self._label_counters = {}

    def _ensure_room(self, room_id, step, visited=False, inferred=False):
        if room_id not in self.rooms:
            self.rooms[room_id] = {
                "id": room_id,
                "visited": bool(visited),
                "inferred": bool(inferred and not visited),
                "exits": {},
                "first_seen_step": step,
                "last_seen_step": step,
            }
        else:
            r = self.rooms[room_id]
            r["last_seen_step"] = step
            if visited:
                r["visited"] = True
                r["inferred"] = False
            elif inferred and not r["visited"]:
                r["inferred"] = True
        return self.rooms[room_id]

    def _record_edge(self, room_a, direction, status, step, to_room=None, reason=None):
        ex = self.rooms[room_a]["exits"].setdefault(
            direction, {"status": "unknown", "to": None, "history": []}
        )
        prev = ex["status"]
        rec = {"step": step, "status": status, "to": to_room, "reason": reason}
        ex["history"].append(rec)
        ex["status"] = status
        if to_room is not None:
            ex["to"] = to_room

        edge = self.connections.setdefault(
            (room_a, direction),
            {
                "from": room_a,
                "direction": direction,
                "to": to_room,
                "status": status,
                "verified": status == "open",
                "history": [],
            },
        )
        edge["history"].append(rec)
        edge["status"] = status
        edge["verified"] = edge["verified"] or (status == "open")
        if to_room is not None:
            edge["to"] = to_room

        if prev not in ("unknown", status):
            self.events.append({
                "type": "door_state_change",
                "step": step,
                "room": room_a,
                "direction": direction,
                "from_status": prev,
                "to_status": status,
                "to_room": to_room,
            })

    def _mint_id(self, label):
        i = self._label_counters.get(label, 0)
        self._label_counters[label] = i + 1
        suffix = chr(65 + i) if i < 26 else str(i)
        return f"{label}_{suffix}"

    def _match_object(self, det, room_id, xy, step):
        label = det.get("label", "object")
        attrs = det.get("attributes") or {}
        color = attrs.get("color") if self.color_matching else None

        best_id = None
        best_score = float("inf")

        for oid, obj in self.objects.items():
            if obj["label"] != label:
                continue
            oattrs = (obj.get("state") or {}).get("attributes") or {}
            ocolor = oattrs.get("color") if self.color_matching else None
            if self.color_matching and color and ocolor and color != ocolor:
                continue

            score = 0.0 if obj["location"] == room_id else (2.5 if obj["status"] == "missing" else 5.0)
            if xy is not None and obj.get("xy") is not None:
                d = math.dist(xy, obj["xy"])
                if obj["location"] == room_id and d > 2.5:
                    continue
                score += d
            elif obj["location"] != room_id:
                score += 2.0

            if self.color_matching and color and ocolor == color:
                score -= 0.5

            if score < best_score and score < 4.5:
                best_score = score
                best_id = oid

        if best_id is not None:
            return best_id

        nid = self._mint_id(label)
        self.objects[nid] = {
            "id": nid,
            "label": label,
            "location": room_id,
            "xy": list(xy) if xy is not None else None,
            "state": {
                "partially_visible": bool(det.get("partially_visible", False)),
                "attributes": copy.deepcopy(attrs),
            },
            "relations": [],
            "confidence": det.get("confidence", 0.5),
            "last_seen_step": step,
            "status": "known",
            "history": [],
        }
        return nid

    def update_world_model(self, observation):
        step = observation.get("step", len(self.snapshots))
        room_id = observation["location_id"]
        pose = observation.get("pose") or {}
        act = observation.get("last_action") or {}
        out = observation.get("last_outcome") or {}
        status = out.get("status")

        room = self._ensure_room(room_id, step, visited=True)

        if self._last_location and act.get("action") == "MOVE_TO_ADJACENT_LOCATION":
            d = act.get("direction")
            prev = self._last_location
            if status == "success" and d:
                self._record_edge(prev, d, "open", step, to_room=room_id)
                if d in OPPOSITE_DIR:
                    self._ensure_room(room_id, step, visited=True)
                    self._record_edge(room_id, OPPOSITE_DIR[d], "open", step, to_room=prev)
            elif d and status in ("door_locked", "blocked", "failed"):
                self._record_edge(prev, d, "blocked", step, reason=status)

        for ex in observation.get("exits") or []:
            d = ex.get("direction") if isinstance(ex, dict) else ex
            has_door = ex.get("doorway", True) if isinstance(ex, dict) else True
            if d and has_door and d not in room["exits"]:
                self._record_edge(room_id, d, "unknown", step)

        for g in (out.get("glimpses") or observation.get("glimpses") or []):
            if isinstance(g, dict) and g.get("direction") and g.get("location_id"):
                self._ensure_room(g["location_id"], step, inferred=True)
                if room["exits"].get(g["direction"], {}).get("status") == "unknown":
                    room["exits"][g["direction"]]["to"] = g["location_id"]

        dets = observation.get("detections") or []
        det_map = {}
        seen = set()

        for det in dets:
            xy = None
            if (
                pose
                and {"x", "y", "heading"} <= set(pose)
                and det.get("bearing_deg") is not None
                and det.get("distance_m") is not None
            ):
                wx, wy = to_world_xy(pose, det["bearing_deg"], det["distance_m"])
                xy = [round(wx, 2), round(wy, 2)]

            oid = self._match_object(det, room_id, xy, step)
            det_map[det["det_id"]] = oid
            seen.add(oid)

            obj = self.objects[oid]
            if obj["location"] != room_id or obj["status"] == "missing":
                self.events.append({
                    "type": "object_relocated_or_resighted",
                    "step": step,
                    "object_id": oid,
                    "from_location": obj["location"],
                    "to_location": room_id,
                    "previous_status": obj["status"],
                })

            obj["location"] = room_id
            obj["last_seen_step"] = step
            obj["status"] = "known"
            if xy is not None:
                obj["xy"] = xy
            obj["confidence"] = det.get("confidence", obj.get("confidence", 0.5))

            attrs = copy.deepcopy((obj["state"].get("attributes") or {}))
            attrs.update(det.get("attributes") or {})
            obj["state"] = {
                "partially_visible": bool(det.get("partially_visible", False)),
                "attributes": attrs,
            }
            obj["history"].append({
                "step": step,
                "status": "seen",
                "location": room_id,
                "xy": xy,
                "confidence": obj["confidence"],
            })

        for det in dets:
            src = det_map[det["det_id"]]
            rels = [
                (r.get("type"), det_map.get(r.get("target"), r.get("target")))
                for r in (det.get("relations") or [])
            ]
            if rels:
                self.objects[src]["relations"] = rels

        for oid, obj in self.objects.items():
            if obj["location"] == room_id and oid not in seen and obj["status"] == "known":
                obj["status"] = "missing"
                obj["history"].append({
                    "step": step,
                    "status": "missing",
                    "location": room_id,
                    "last_seen_step": obj["last_seen_step"],
                })
                self.events.append({
                    "type": "object_missing",
                    "step": step,
                    "object_id": oid,
                    "location": room_id,
                    "last_seen_step": obj["last_seen_step"],
                })

        self._last_location = room_id
        self.snapshots[step] = copy.deepcopy(self.get_map())

    def get_spatial_context(self, location):
        room = self.rooms.get(location)
        if not room:
            return {
                "location": location,
                "known": False,
                "neighbours": [],
                "objects": [],
                "relations": [],
                "unknown_exits": [],
            }
        objs = [
            copy.deepcopy(o)
            for o in self.objects.values()
            if o["location"] == location and o["status"] == "known"
        ]
        return {
            "location": location,
            "known": True,
            "visited": room["visited"],
            "inferred": room["inferred"],
            "neighbours": [
                {"direction": d, "to": i.get("to"), "status": i.get("status", "unknown")}
                for d, i in room["exits"].items()
            ],
            "objects": objs,
            "relations": [
                [o["id"], rt, tid]
                for o in objs
                for rt, tid in (o.get("relations") or [])
            ],
            "unknown_exits": [
                d for d, i in room["exits"].items() if i.get("status") == "unknown"
            ],
        }

    def get_map(self):
        return {
            "rooms": copy.deepcopy(self.rooms),
            "edges": [
                {
                    "from": r,
                    "direction": d,
                    "to": i.get("to"),
                    "status": i.get("status", "unknown"),
                    "history_len": len(i.get("history") or []),
                }
                for r, rm in self.rooms.items()
                for d, i in rm["exits"].items()
            ],
            "objects": copy.deepcopy(self.objects),
            "events": copy.deepcopy(self.events),
        }

    def relation_between(self, obj_a, obj_b):
        def matches(oid, query):
            if oid == query:
                return True
            obj = self.objects.get(oid)
            return bool(obj and obj.get("label") == query)

        return [
            {"from": oid, "relation": rt, "to": tid}
            for oid, o in self.objects.items()
            for rt, tid in (o.get("relations") or [])
            if (matches(oid, obj_a) and matches(tid, obj_b))
            or (matches(oid, obj_b) and matches(tid, obj_a))
        ]

    def connection_between(self, room_a, room_b):
        return [
            {
                "from": r,
                "to": i.get("to"),
                "direction": d,
                "status": i.get("status", "unknown"),
                "history": copy.deepcopy(i.get("history") or []),
            }
            for r, rm in self.rooms.items()
            for d, i in rm["exits"].items()
            if {r, i.get("to")} == {room_a, room_b}
        ]

    def reachable_rooms(self, start):
        if start not in self.rooms:
            return []
        seen = {start}
        q = deque([start])
        while q:
            c = q.popleft()
            for i in self.rooms[c]["exits"].values():
                n = i.get("to")
                if i.get("status") == "open" and n and n not in seen:
                    seen.add(n)
                    q.append(n)
        return sorted(seen)

    def shortest_known_route(self, room_a, room_b):
        if room_a not in self.rooms or room_b not in self.rooms:
            return None
        if room_a == room_b:
            return [room_a]
        seen = {room_a}
        q = deque([(room_a, [room_a])])
        while q:
            c, p = q.popleft()
            for i in self.rooms[c]["exits"].values():
                n = i.get("to")
                if i.get("status") == "open" and n and n not in seen:
                    if n == room_b:
                        return p + [n]
                    seen.add(n)
                    q.append((n, p + [n]))
        return None

    def unverified_connections(self):
        return [
            {"room": r, "direction": d, "status": i.get("status", "unknown"), "to": i.get("to")}
            for r, rm in self.rooms.items()
            for d, i in rm["exits"].items()
            if i.get("status") != "blocked" and (i.get("status") == "unknown" or i.get("to") is None)
        ]

    def last_seen(self, label, **attributes):
        cands = [
            o
            for o in self.objects.values()
            if o["label"] == label
            and all(
                ((o.get("state") or {}).get("attributes") or {}).get(k) == v
                for k, v in attributes.items()
            )
        ]
        if not cands:
            return None
        b = max(cands, key=lambda o: o["last_seen_step"])
        return {
            "id": b["id"],
            "location": b["location"],
            "xy": b["xy"],
            "last_seen_step": b["last_seen_step"],
            "status": b["status"],
            "confidence": b.get("confidence"),
        }

    def promising_unexplored(self):
        leads = []
        for r, rm in self.rooms.items():
            for d, i in rm["exits"].items():
                if i.get("status") == "unknown":
                    leads.append({
                        "room": r,
                        "direction": d,
                        "reason": f"Unverified {d} doorway in visited room {r}",
                    })
                elif (
                    i.get("to")
                    and i["to"] in self.rooms
                    and not self.rooms[i["to"]]["visited"]
                ):
                    leads.append({
                        "room": i["to"],
                        "direction": d,
                        "reason": f"Inferred room {i['to']} reached via {r} ({d}) has not been visited",
                    })
        return leads
