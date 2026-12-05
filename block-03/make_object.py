"""
Blokk 03-A: objektum – kék testu, kettengelyes, negyekerekes kis robotjarmu.

Blender Python szkript (bpy). Futtathathato a Blenderben:
    blender --background --python make_object.py

Megteremtett objektumok (neve):
    body, wheel_FL, wheel_FR, wheel_RL, wheel_RR, sensor
A kerekek kozulletek mesh-ek, legalabb ket eltoltes X es Y iranyban;
a test es a szennor elsoaltal mesh. Van anyag, kamera, feny, latos 3D geometria.
Render kimenet: object.png (kamera thickben).

MEGJEGYZES: A blokk leadasa során nem ertheto el ertelmezesre Blender
kornyezet (nincs telepítve, telepites engedely nelkul), igy a szkriptet nem
lehetott futtatni/validalni, es az object.blend / object.png kimenet nem
keszulhetett el. A szkript Blender-el 혼자 ujrageneralhato.
"""

import bpy


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def blue_material():
    mat = bpy.data.materials.new(name="RobotBlue")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.0, 0.25, 0.85, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.45
    return mat


def grey_material():
    mat = bpy.data.materials.new(name="WheelGrey")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.2, 0.2, 0.2, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.6
    return mat


def make_object():
    clear_scene()

    # --- Test: kettengelyes, kék, lapos dobozalak test ---
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.55))
    body = bpy.context.active_object
    body.name = "body"
    body.scale = (1.15, 0.62, 0.42)
    body.data.materials.append(blue_material())

    # --- Negyek kerkek: elsoaltal mesh, legalabb ket eltoltes X es Y iranyban
    wheel_positions = {
        "wheel_FL": (0.85, 0.55, 0.30),   # front-left
        "wheel_FR": (0.85, -0.55, 0.30),  # front-right
        "wheel_RL": (-0.85, 0.55, 0.30),  # rear-left
        "wheel_RR": (-0.85, -0.55, 0.30), # rear-right
    }
    for name, loc in wheel_positions.items():
        bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=0.42, location=loc)
        wheel = bpy.context.active_object
        wheel.name = name
        wheel.rotation_euler = (0.0, 1.5708, 0.0)  # kertek forgas-tengelye Y iranyba
        wheel.data.materials.append(grey_material())

    # --- Szennor: elsoaltal mesh ---
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.14, location=(0.55, 0.0, 0.95))
    sensor = bpy.context.active_object
    sensor.name = "sensor"
    sensor.data.materials.append(blue_material())

    # --- Kamera ---
    bpy.ops.object.camera_add(location=(2.6, -2.6, 1.6))
    camera = bpy.context.active_object
    camera.rotation_euler = (1.05, 0.0, 0.785)
    bpy.context.scene.camera = camera

    # --- Feny ---
    bpy.ops.object.light_add(type="POINT", location=(2.5, -2.5, 4.5))
    light = bpy.context.active_object
    light.data.energy = 800

    # --- Render beallitasok ---
    scene = bpy.context.scene
    scene.render.filepath = "object.png"
    scene.render.resolution_x = 640
    scene.render.resolution_y = 480
    scene.render.fps = 24

    return {"body": body, "sensor": sensor}


if __name__ == "__main__":
    make_object()
