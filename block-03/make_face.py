# Blokk 03-B: arc - stylizalt emberi arc animacioval.
# Blender Python szkript (bpy). Futtathathato a Blenderben:
#   blender --background --python make_face.py
#
# Megteremtett objektumok (neve): head, eye_L, eye_R, mouth
# Animacio: szemluk becsukodas (blink) es szajmozgas objektum-transformacio
# (scale) alapjan, legalabb ket kulsoertekkkel; 1-48 kepkocka, 24 fps.
# Render kimenet: face.png.
#
# MEGJEGYZES: a blokk leadasa durante nem ertheto el ertelmezesre Blender
# kornyezet (nincs telepítve, telepites engedely nelkul), igy a szkriptet nem
# lehetott futtatni/validalni, es a face.blend / face.png kimenet nem
# keszulhetett el. A szkript Blender-el 혼자 ujrageneralhato.

import bpy


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def skin_material():
    mat = bpy.data.materials.new(name="FaceSkin")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.95, 0.82, 0.72, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.5
    return mat


def black_material():
    mat = bpy.data.materials.new(name="FeatureBlack")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.8
    return mat


def make_face():
    clear_scene()

    # Fej
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0.0, 0.0, 0.0))
    head = bpy.context.active_object
    head.name = "head"
    head.scale = (1.0, 1.25, 1.05)
    head.data.materials.append(skin_material())

    # Szemek
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, location=(-0.38, 0.82, 0.12))
    eye_L = bpy.context.active_object
    eye_L.name = "eye_L"
    eye_L.data.materials.append(black_material())

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.17, location=(0.38, 0.82, 0.12))
    eye_R = bpy.context.active_object
    eye_R.name = "eye_R"
    eye_R.data.materials.append(black_material())

    # Szaj
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.20, location=(0.0, 0.92, -0.30))
    mouth = bpy.context.active_object
    mouth.name = "mouth"
    mouth.scale = (0.62, 0.45, 0.45)
    mouth.data.materials.append(black_material())

    # Kamera
    bpy.ops.object.camera_add(location=(0.0, -2.8, 0.5))
    camera = bpy.context.active_object
    camera.rotation_euler = (1.5708, 0.0, 0.0)
    bpy.context.scene.camera = camera

    # Feny
    bpy.ops.object.light_add(type="POINT", location=(0.0, -2.8, 2.5))
    light = bpy.context.active_object
    light.data.energy = 1000

    # Animacio: 1-48 kepkocka, 24 fps
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = 48
    scene.render.fps = 24
    scene.render.filepath = "face.png"
    scene.render.resolution_x = 640
    scene.render.resolution_y = 480

    # Szemluk becsukodas (blink): szemek Z-tengelyben torlodik es ujranyitnak
    for eye in (eye_L, eye_R):
        eye.scale = (1.0, 1.0, 1.0)
        eye.keyframe_insert(data_path="scale", frame=1)
        eye.scale = (1.0, 1.0, 0.06)
        eye.keyframe_insert(data_path="scale", frame=10)
        eye.scale = (1.0, 1.0, 1.0)
        eye.keyframe_insert(data_path="scale", frame=18)
        eye.scale = (1.0, 1.0, 0.06)
        eye.keyframe_insert(data_path="scale", frame=30)
        eye.scale = (1.0, 1.0, 1.0)
        eye.keyframe_insert(data_path="scale", frame=48)

    # Szajmozgas: szaj Y-tengyelen nyil es zagodik
    mouth.scale = (0.62, 0.45, 0.45)
    mouth.keyframe_insert(data_path="scale", frame=1)
    mouth.scale = (0.62, 0.20, 0.45)
    mouth.keyframe_insert(data_path="scale", frame=14)
    mouth.scale = (0.62, 0.45, 0.45)
    mouth.keyframe_insert(data_path="scale", frame=28)
    mouth.scale = (0.62, 0.18, 0.45)
    mouth.keyframe_insert(data_path="scale", frame=42)
    mouth.scale = (0.62, 0.45, 0.45)
    mouth.keyframe_insert(data_path="scale", frame=48)

    return {"head": head, "eye_L": eye_L, "eye_R": eye_R, "mouth": mouth}


if __name__ == "__main__":
    make_face()
