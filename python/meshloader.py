import trimesh
import numpy as np

class MeshLoader():
    def __init__(self, filename):
        scene = trimesh.load(filename, force='scene')
        first_geom_key = list(scene.geometry.keys())[0]
        mesh_data = scene.geometry[first_geom_key]

        self.vcoords = np.array(mesh_data.vertices, dtype='float32')
        self.vnormals = np.array(mesh_data.vertex_normals, dtype='float32')
        self.vindices = np.array(mesh_data.faces, dtype='uint32')

        if hasattr(mesh_data.visual, 'uv'):
            self.vtexcoords = np.array(mesh_data.visual.uv, dtype='float32')
        else:
            print(f"Aviso: O modelo '{filename}' não tem coordenadas de textura (UVs).")
            self.vtexcoords = np.zeros((len(self.vcoords), 2), dtype='float32')
        
        self.pil_image = None
        if hasattr(mesh_data.visual, 'material') and hasattr(mesh_data.visual.material, 'baseColorTexture'):
            self.pil_image = mesh_data.visual.material.baseColorTexture
