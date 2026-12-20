"""Preserve the film's scene-linear haze. Filter the noisy Cycles mist pass, not the beauty image."""


def connect(s, kind="soft"):
    g = s.compositing_node_group
    if g is None:
        return ""
    raw = next(k for k in g.nodes if k.bl_idname == "CompositorNodeRLayers")
    plug = next(k for k in g.nodes if k.label == "消光系数").inputs[0]
    if any(
        k.bl_idname == "CompositorNodeBilateralblur" and k.label != "发丝边缘的水汽" for k in g.nodes
    ):
        return "original"
    if kind == "base":
        g.links.new(raw.outputs["Mist"], plug)
        return kind
    for k in list(g.nodes):
        if k.label in ("水汽净化", "发丝边缘的水汽"):
            g.nodes.remove(k)
    source = raw.outputs["Mist"]
    if kind in ("soft", "quiet", "denoise"):
        clean = g.nodes.new("CompositorNodeDenoise")
        clean.label = "水汽净化"
        clean.location = (-650, -465)
        g.links.new(source, clean.inputs[0])
        source = clean.outputs[0]
    if kind in ("soft", "quiet", "guide"):
        bilateral = g.nodes.new("CompositorNodeBilateralblur")
        bilateral.label = "发丝边缘的水汽"
        bilateral.location = (-410, -465)
        bilateral.inputs["Size"].default_value = 4 if kind == "quiet" else 3
        bilateral.inputs["Threshold"].default_value = 0.018 if kind == "quiet" else 0.031
        g.links.new(raw.outputs["Image"], bilateral.inputs["Determinator"])
        g.links.new(source, bilateral.inputs[0])
        source = bilateral.outputs[0]
    g.links.new(source, plug)
    return kind
