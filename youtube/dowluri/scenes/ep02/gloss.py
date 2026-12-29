import os, bpy
SKIN=lambda n:any(w in n for w in("skin","face","head","nose","ear","hand"))
def gloss():
    """clear-coat over every surface: a soft highlight from the lamps and a bright rim, stronger on hair, tiles, wood and paint than on cloth"""
    if os.environ.get("NOGLOSS"): return
    seen=set()
    for l in bpy.data.lights: l.specular_factor=2.2 if l.type=="SUN" else 5.
    for o in bpy.data.objects:
        if o.type!="MESH": continue
        for sl in o.material_slots:
            mt=sl.material
            if not mt or mt.name in seen or not mt.node_tree or mt.surface_render_method=="BLENDED" or mt.use_backface_culling: continue
            seen.add(mt.name); nt=mt.node_tree; b=[x for x in nt.nodes if x.type=="BSDF_DIFFUSE"]
            if len(b)!=1 or not b[0].outputs[0].links: continue
            to=b[0].outputs[0].links[0].to_socket; im_=" ".join(x.image.name for x in nt.nodes if x.type=="TEX_IMAGE" and x.image); n=mt.name.lower()
            r,k=(.55,.30) if "cloth" in im_ or "quilt" in im_ else (.28,.70) if "hair" in n else (.45,.16) if SKIN(n) or "face" in im_.lower() else (.50,.18) if "leaf" in n or "leaves" in n or "canop" in n or "grass" in n else (.30,.70)
            if os.environ.get("GLNAMES"): print("GL",mt.name,im_[:30],k,flush=True)
            g=nt.nodes.new("ShaderNodeBsdfAnisotropic"); g.inputs["Roughness"].default_value=r; tw=.13 if "hair" in n else .03 if k<.2 else .14; q=b[0].inputs[0]; tm=nt.nodes.new("ShaderNodeMix"); tm.data_type="RGBA"; tm.inputs[0].default_value=tw; tm.inputs[7].default_value=(1,1,1,1)
            if q.is_linked: nt.links.new(q.links[0].from_socket,tm.inputs[6])
            else: tm.inputs[6].default_value=q.default_value[:]
            nt.links.new(tm.outputs[2],g.inputs["Color"])
            lw=nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.30; ml=nt.nodes.new("ShaderNodeMath"); ml.operation="MULTIPLY_ADD"; ml.inputs[1].default_value=.30*k; ml.inputs[2].default_value=.16*k; nt.links.new(lw.outputs["Fresnel"],ml.inputs[0])
            mx=nt.nodes.new("ShaderNodeMixShader"); nt.links.new(ml.outputs[0],mx.inputs[0]); nt.links.new(b[0].outputs[0],mx.inputs[1]); nt.links.new(g.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],to)
