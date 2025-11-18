from OpenGL.GL import *
from shape import Shape
import numpy as np
from meshloader import MeshLoader
from texture import *


class Mesh (Shape):
  def __init__ (self, filename):
    m = MeshLoader(filename) # carrega os atributos do arquivo

    vcoords = m.vcoords
    vnormals = m.vnormals
    vindices = m.vindices
    vtexcoords = m.vtexcoords

    self.texture = None
    if m.pil_image:
        self.texture = Texture(varname="decal", pil_image=m.pil_image)

    # create VAO
    self.vao = glGenVertexArrays(1)
    glBindVertexArray(self.vao)

    ids = glGenBuffers(4)

    # 0: Coordenadas (vcoords)
    glBindBuffer(GL_ARRAY_BUFFER,ids[0])
    glBufferData(GL_ARRAY_BUFFER,vcoords.nbytes,vcoords,GL_STATIC_DRAW)
    glVertexAttribPointer(0,3,GL_FLOAT,GL_FALSE,0,None)
    glEnableVertexAttribArray(0) 
    
    # 1: Normais (vnormals)
    glBindBuffer(GL_ARRAY_BUFFER,ids[1])
    glBufferData(GL_ARRAY_BUFFER,vnormals.nbytes,vnormals,GL_STATIC_DRAW)
    glVertexAttribPointer(1,3,GL_FLOAT,GL_FALSE,0,None)
    glEnableVertexAttribArray(1) 
    
    # 2: Índices (vindices)
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER,ids[2])
    glBufferData(GL_ELEMENT_ARRAY_BUFFER,vindices.nbytes,vindices,GL_STATIC_DRAW)
    
    glBindBuffer(GL_ARRAY_BUFFER,ids[3])
    glBufferData(GL_ARRAY_BUFFER,vtexcoords.nbytes,vtexcoords,GL_STATIC_DRAW)
    glVertexAttribPointer(3,2,GL_FLOAT,GL_FALSE,0,None) 
    glEnableVertexAttribArray(3)

    self.nind = vindices.size

  def Draw (self, st):
    glBindVertexArray(self.vao)
    glDrawElements(GL_TRIANGLES,self.nind,GL_UNSIGNED_INT,None)

  def GetTexture(self):
    return self.texture
