from transform import *
from shader import *
from mesh import *
from node import *
from material import *
from typing import List

GRID = 4

def createFloorGrid(shader: Shader, mesh: Mesh, material: Material) -> Node:
    trf_chao = Transform()
    node_chao = Node(shader, trf_chao,[material, mesh.GetTexture()])

    for x in range(GRID):
        for z in range(GRID):
            trf_bloco = Transform()

            pos_x = (x - GRID / 2) * 0.04
            pos_z = (z - GRID / 2) * 0.04
            trf_bloco.Translate(pos_x, 0.0, pos_z) 
            
            node_bloco = Node(trf=trf_bloco, 
                              shps=[mesh])
            node_chao.AddNode(node_bloco)
    return node_chao


def createWallGrid(shader: Shader, mesh: List[Mesh], material: Material) -> Node:
    global mapa_meshes
    mapa_meshes = {
        'N': mesh[0],
        'S': mesh[2],
        'P': mesh[1]
    }

    layout_fundo = ["S","P","P","S"]
    layout_lat = ["N", "N", "N", "N"]

    node_parede_fundo = createWallGrideFundo(mesh,material,layout_fundo)
    node_parede_lateral = createWallGrideLat(mesh,material,layout_lat)
    
    trf_parede = Transform()
    node_parede = Node(shader, trf_parede)
    
    node_parede.AddNode(node_parede_fundo)
    node_parede.AddNode(node_parede_lateral)

    return node_parede

def createWallGrideFundo(mesh: Mesh, material: Material, layout: List[str]) -> Node:
    global mapa_meshes

    trf_parede_fundo_pai = Transform()
    trf_parede_fundo_pai.Translate(0.0, 0.0, -0.08)
    
    node_parede_fundo_pai = Node(trf=trf_parede_fundo_pai)
    
    GRID = len(layout)
    for x in range(GRID):
        trf_bloco = Transform()

        tipo_bloco = layout[x]
        mesh_para_usar = mapa_meshes.get(tipo_bloco) 

        pos_x = (x - GRID / 2) * 0.04
        trf_bloco.Translate(pos_x, 0.0, 0.0)

        node_bloco = Node(trf=trf_bloco,apps=[material, mesh_para_usar.GetTexture()],shps=[mesh_para_usar])
        node_parede_fundo_pai.AddNode(node_bloco)
    return node_parede_fundo_pai

def createWallGrideLat(mesh: Mesh, material: Material, layout: List[str]) -> Node:
    global mapa_meshes

    trf_parede_esq_pai = Transform()
    trf_parede_esq_pai.Translate(-0.08, 0.0, -0.04)
    trf_parede_esq_pai.Rotate(90.0, 0.0, 1.0, 0.0)

    node_parede_esq_pai = Node(trf=trf_parede_esq_pai)

    GRID = len(layout)
    for z in range(GRID):
        trf_bloco = Transform()

        tipo_bloco = layout[z]
        mesh_para_usar = mapa_meshes.get(tipo_bloco)

        pos_x = (z - GRID / 2) * 0.04
        trf_bloco.Translate(pos_x, 0.0, 0.0)

        node_bloco = Node(trf=trf_bloco,apps=[material,mesh_para_usar.GetTexture()],shps=[mesh_para_usar])
        node_parede_esq_pai.AddNode(node_bloco)
    return node_parede_esq_pai

def createPrateleira(shader: Shader, mesh: Mesh, material: Material) -> Node:
    trf_prateleira = Transform()
    trf_prateleira.Translate(-0.09, 0.034, -0.06)
    trf_prateleira.Rotate(90,0.0,1.0,0.0)

    node_prateleira = Node(shader,trf=trf_prateleira,apps=[material, mesh.GetTexture()])
    
    for x in range(GRID - 1):
        trf_bloco = Transform()

        pos_x = (x - GRID / 2) * 0.04
        trf_bloco.Translate(pos_x, 0.0, 0.0)

        node_bloco = Node(trf=trf_bloco,shps=[mesh])
        node_prateleira.AddNode(node_bloco)

    return trf_prateleira, node_prateleira

