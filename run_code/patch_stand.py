import json, os, shutil, sys
NAME = "TVStand_top_surface_at_height_1.4_free_shelf_in_front_of_TV_place_items_at_y_1.55_z_-43"
SIZE = [1.4, 1.4, 2.0]
POS = [40.0, 0.7, -43.5]
def patch_snap(path, out):
    s = json.load(open(path, encoding="utf-8"))
    n = 0
    for o in s["instance"]["workspace_children"]:
        if o.get("name") in ("TVStand", NAME) and o.get("part"):
            o["name"] = NAME
            o["part"]["size"] = list(SIZE)
            o["part"]["position"] = list(POS)
            o["part"]["cframe"]["position"] = list(POS)
            n += 1
    assert n == 1, "expected exactly one stand, found %d" % n
    json.dump(s, open(out, "w", encoding="utf-8"), separators=(",", ":"))
    json.load(open(out, encoding="utf-8"))  # re-read to prove it is valid JSON
    return n
def patch_defs(path):
    d = json.load(open(path, encoding="utf-8"))
    e = d.get("58")
    if e and e.get("type") == "part" and e.get("position") and abs(e["position"][1] - 0.7) < 1e-6:
        e["size"] = list(SIZE); e["position"] = list(POS)
        json.dump(d, open(path + ".tmp", "w", encoding="utf-8"), separators=(",", ":"))
        os.replace(path + ".tmp", path)
        return True
    return False
if __name__ == "__main__":
    run = sys.argv[1]
    snap = os.path.join(run, "snap.json")
    shutil.copy2(snap, os.path.join(run, "snap_before_stand.json"))
    patch_snap(snap, snap + ".tmp")
    os.replace(snap + ".tmp", snap)
    try:
        print("defs patched:", patch_defs(os.path.join(run, "world_defs.json")))
    except Exception as ex:
        print("defs not patched:", ex)
    print("snapshot patched")
