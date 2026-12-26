"""Sets how Godot imports the delivery: mipmaps, compression on the card, no extra levels. Run after Godot has imported the folder once.
python godot_imports.py PROJECT_WITH_VEHICLES_IMPORTED"""
import paths
import os, re, shutil, sys

ROOT = paths.VEHICLES
NORMAL = {"compress/mode": "2", "compress/high_quality": "true", "compress/normal_map": "1", "mipmaps/generate": "true", "detect_3d/compress_to": "0"}
COLOUR = {"compress/mode": "2", "compress/high_quality": "true", "compress/normal_map": "2", "mipmaps/generate": "true", "detect_3d/compress_to": "0"}
SCENE = {"meshes/generate_lods": "false", "meshes/light_baking": "0", "nodes/use_name_suffixes": "false", "nodes/use_node_type_suffixes": "false", "animation/remove_immutable_tracks": "false"}


def settle(text, wanted):
    for key, value in wanted.items():
        text = re.sub(rf"^{re.escape(key)}=.*$", f"{key}={value}", text, flags=re.M)
    return text


def main(project):
    done = 0
    for folder, _, files in os.walk(os.path.join(project, "vehicles")):
        for f in files:
            here = os.path.join(folder, f)
            there = os.path.join(ROOT, os.path.relpath(here, os.path.join(project, "vehicles")))
            if f.endswith(".uid"):
                shutil.copy(here, there)
            if not f.endswith(".import"):
                continue
            text = open(here, encoding="utf8").read()
            if not os.path.exists(there[:-7]):
                continue
            if 'importer="texture"' in text:
                text = settle(text, NORMAL if "_normal" in f and "drops" not in f else COLOUR)
                text = re.sub(r'metadata=\{.*?\}', 'metadata={\n"vram_texture": true\n}', text, flags=re.S)
                text = re.sub(r'^path="(.*)\.ctex"$', r'path="\1.ctex"', text, flags=re.M)
            elif 'importer="scene"' in text:
                text = settle(text, SCENE)
            open(there, "w", encoding="utf8").write(text)
            done += 1
    print(done, "import files settled")


if __name__ == "__main__":
    main(sys.argv[1])
