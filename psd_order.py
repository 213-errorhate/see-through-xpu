"""Prepare browser previews and write a reordered copy using psd-tools."""
import json
from pathlib import Path
import sys
import subprocess
import uuid


def process(source, folder, order=None):
    from run_xpu import python
    result = subprocess.run(
        [str(python), "-X", "utf8", __file__, str(source), str(folder)],
        input=json.dumps(order), capture_output=True, encoding="utf-8", errors="replace"
    )
    if result.returncode:
        raise ValueError((result.stderr.strip().splitlines() or ["PSD 处理失败"])[-1])
    return json.loads(result.stdout)


def match_binding(source, job):
    # PSD2Live may need a single merged layer for the left/right pair.
    names = [job["layers"]["items"][i]["name"] for i in job["saved_order"]]
    ranks = {name.removesuffix("-l").removesuffix("-r"): i for i, name in enumerate(names)}
    return Path(process(source, source.parent / "ordered", ranks))


def edit(source, folder, order):
    from psd_tools import PSDImage
    from utils.eye_order import eye_order
    doc = PSDImage.open(source)
    layers = list(doc)
    if not layers or any(layer.kind != "pixel" or layer.clipping for layer in layers):
        raise ValueError("排序支持独立像素图层。含分组或剪贴蒙版的 PSD 请取消排序后直接绑定。")
    folder.mkdir(parents=True, exist_ok=True)
    if order is None:
        names = [layer.name for layer in layers]
        items = []
        for i, layer in enumerate(layers):
            item = dict(name=layer.name, x=layer.left, y=layer.top, w=layer.width, h=layer.height)
            if layer.visible and layer.width and layer.height:
                image = layer.composite()
                if image is not None:
                    image.save(folder / f"{i}.png")
                    item["image"] = True
            items.append(item)
        return dict(width=doc.width, height=doc.height, items=items, suggested=eye_order(names))
    if isinstance(order, dict):
        order = sorted(range(len(layers)), key=lambda i: order.get(layers[i].name, i))
    if sorted(order) != list(range(len(layers))):
        raise ValueError("无效图层顺序")
    doc.extend([layers[i] for i in order])
    target = folder / source.name
    temporary = folder / (uuid.uuid4().hex + ".tmp")
    try:
        doc.save(temporary)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    return str(target)


if __name__ == "__main__":
    result = edit(Path(sys.argv[1]), Path(sys.argv[2]), json.load(sys.stdin))
    print(json.dumps(result, ensure_ascii=True))
