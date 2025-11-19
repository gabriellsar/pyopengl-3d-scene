import glfw
from OpenGL.GL import *
from OpenGL.GL.shaders import *
from PIL import Image, ImageOps

import glm
from camera3d import *
from light import *
from shader import *
from material import *
from transform import *
from node import *
from scene import *
from cube import * 
from sphere import * 
from texture import * 
from polyoffset import * 
from quad import *
from mesh import *
from framebuffer import *
from texdepth import *
from state import *


def main():
    if not glfw.init():
        return
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR,4)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR,1)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
    glfw.window_hint(glfw.OPENGL_FORWARD_COMPAT,GL_TRUE)
    win = glfw.create_window(800, 550, "Hello World", None, None)
    if not win:
        glfw.terminate()
        return
    glfw.set_key_callback(win,keyboard)
    glfw.make_context_current(win)
    print("OpenGL version: ",glGetString(GL_VERSION))

    initialize(win)
    while not glfw.window_should_close(win):
        display(win)
        glfw.swap_buffers(win)
        glfw.poll_events()

viewer_pos = glm.vec3(0,0,20)

def initialize (win): 
    glClearColor(0,0,0,0)
    glEnable(GL_DEPTH_TEST)
    glEnable(GL_CULL_FACE)

    # create objects
    global camera
    camera = Camera3D(viewer_pos[0],viewer_pos[1],viewer_pos[2])
    camera.SetCenter(0.0,0.5,0.0)
    arcball = camera.CreateArcball()
    arcball.Attach(win)

    light = Light(0.0,9.7,0.0,1.0,"world")

    quad = Quad()
    cube = Cube()
    sphere = Sphere()

    white = Material(1.0,1.0,1.0)
    white_alpha = Material(1.0,1.0,1.0,0.5)
    shadow_mat = Material(0.0, 0.0, 0.0, 0.5)

    shader = Shader(light,"world")
    shader.AttachVertexShader("shaders/ilum_vert/vertex.glsl")
    shader.AttachFragmentShader("shaders/ilum_vert/fragment.glsl")
    shader.Link()

    room_node,node_fundo,node_teto,node_esq,node_dir,node_chao = create_room(shader,10.0)
    
    node_chao.SetShader(shader)
    node_chao.AddAppearance(white)


    trf_cube = Transform()
    trf_cube.Translate(-2,1.5,2.5)
    trf_cube.Rotate(280,1,0,0)
    trf_cube.Rotate(45,0,1,0)
    trf_cube.Scale(2,2,2)
    
    node_cube = Node(None, trf_cube, [white_alpha], [cube])

    trf_sphere = Transform()
    trf_sphere.Translate(2,1.5,-2.5)
    trf_sphere.Scale(1.5,1.5,1.5)
    
    node_sphere = Node(None, trf_sphere, [white_alpha], [sphere])

    node_cube_shadow = Node(None, trf_cube, [shadow_mat], [cube])
    node_sphere_shadow = Node(None, trf_sphere, [shadow_mat], [sphere])

    global shadow_casters
    shadow_casters = Node(None, None, [], nodes=[node_cube_shadow, node_sphere_shadow])

    trf_light = Transform()
    trf_light.Translate(0,9.8,0)
    trf_light.Scale(2.5,0.2,2.5)
    node_light = Node(shader, trf_light,[white],[cube])

    trf_root = Transform()
    trf_root.Translate(0,-4,0)
    root = Node(shader,trf=trf_root, nodes = [
        room_node,
        node_light,
        node_sphere,
        node_cube
    ])

    global scene, reflector, receiver
    scene = Scene(root)

    trf_room = room_node.trf
    reflector_room_node = Node(shader,trf=trf_room,nodes=[node_fundo])
    reflector = Scene(
        Node(
            shader,
            trf=trf_root, 
            nodes = [reflector_room_node]
        )
    )
    receiver_room_node = Node(shader, trf=trf_room, nodes=[node_chao])
    receiver = Scene(Node(shader, trf=trf_root, nodes=[receiver_room_node]))
    



def display (win):
    global scene, reflector, receiver, shadow_casters
    global camera
    glClear(GL_COLOR_BUFFER_BIT | GL_STENCIL_BUFFER_BIT |GL_DEPTH_BUFFER_BIT)

    root = scene.GetRoot()
    trf = root.trf
    trf_matrix = trf.GetMatrix()

    glEnable(GL_STENCIL_TEST)
    glStencilFunc(GL_NEVER, 1, 0xFFFF)
    glStencilOp(GL_REPLACE, GL_REPLACE, GL_REPLACE)
    reflector.Render(camera)

    glStencilFunc(GL_EQUAL,1,0xFFFF)
    glStencilOp(GL_KEEP, GL_KEEP, GL_KEEP)
    glFrontFace(GL_CW)

    reflection_trf_matrix = Transform()
    reflection_trf_matrix.Translate(0,0,-5)
    reflection_trf_matrix.Scale(1,1,-1)
    reflection_trf_matrix.Translate(0,0,5)
    M_ref = reflection_trf_matrix.GetMatrix()

    M_reflected = M_ref * trf_matrix

    temp_trf = Transform()
    temp_trf.LoadIdentity() 
    temp_trf.MultMatrix(M_reflected)

    root.SetTransform(temp_trf)
    scene.Render(camera)
    root.SetTransform(trf)

    glFrontFace(GL_CCW)
    glDisable(GL_STENCIL_TEST)
    scene.Render(camera)

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    reflector.Render(camera)

    glClear(GL_STENCIL_BUFFER_BIT)
    glStencilFunc(GL_ALWAYS, 1, 0xFFFF)
    glStencilOp(GL_REPLACE, GL_REPLACE, GL_REPLACE)
    glColorMask(GL_FALSE, GL_FALSE, GL_FALSE, GL_FALSE)
    glDepthMask(GL_FALSE)
    
    receiver.Render(camera) 
    
    glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE)
    glDepthMask(GL_TRUE)
    glStencilFunc(GL_EQUAL, 1, 0xFFFF)
    glStencilOp(GL_KEEP, GL_KEEP, GL_KEEP)

    light_pos = glm.vec4(0.0, 9.7, 0.0, 1.0)
    floor_plane = glm.vec4(0.0, 1.0, 0.0, 4.0) 

    M_shadow = shadowMatrix(floor_plane, light_pos)
    trf_shadow = Transform()
    trf_shadow.LoadIdentity()
    trf_shadow.MultMatrix(M_shadow)

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    offset = PolygonOffset(-1.0, -1.0) 
    state = State(camera)
    if root.GetShader():
        root.GetShader().Load(state)
    trf_shadow.Load(state)
    offset.Load(state)
    shadow_casters.Render(state)
    offset.Unload(state)
    trf_shadow.Unload(state)
    if root.GetShader():
        root.GetShader().Unload(state)

    glDisable(GL_STENCIL_TEST)
    glDisable(GL_BLEND)    


def keyboard (win, key, scancode, action, mods):
    if key == glfw.KEY_Q and action == glfw.PRESS:
        glfw.set_window_should_close(win,glfw.TRUE)

def create_room(shader:Shader, room_size:float):
    s = room_size / 10
    trf_room = Transform()
    trf_room.Scale(room_size,room_size,room_size)
    room_node = Node(shader=shader, trf=trf_room)

    # --- 1. Chão ---
    trf_chao = Transform()
    trf_chao.Translate(-s/2,0,s/2)
    trf_chao.Rotate(-90, 1, 0, 0)

    node_chao = Node(trf=trf_chao,shps=[Quad()])
    room_node.AddNode(node_chao) 

    # --- 2. Teto ---
    trf_teto = Transform()
    trf_teto.Translate(-s/2,s,-s/2)
    trf_teto.Rotate(90, 1, 0, 0)
    node_teto = Node(trf=trf_teto,apps=[Material(0.5,0.5,0.5)],shps=[Quad()])
    room_node.AddNode(node_teto)

    # --- 3. Parede do Fundo ---:
    trf_fundo = Transform()
    trf_fundo.Translate(-s/2,0,-s/2)
    node_fundo = Node(trf=trf_fundo,apps=[Material(0,0.8,0,0.65)],shps=[Quad()])

    # --- 4. Parede da Direita ---
    trf_dir = Transform()
    trf_dir.Translate(-s/2,0,s/2) 
    trf_dir.Rotate(90, 0, 1, 0)        
    node_dir = Node(trf=trf_dir,apps=[Material(0.8,0,0)],shps=[Quad()])
    room_node.AddNode(node_dir)

    # --- 5. Parede da Esquerda ---
    trf_esq = Transform()
    trf_esq.Translate(s/2,0,-s/2) 
    trf_esq.Rotate(-90, 0, 1, 0)      

    node_esq = Node(trf=trf_esq,apps=[Material(0,0,0.8)], shps=[Quad()])
    room_node.AddNode(node_esq)

    return room_node,node_fundo,node_teto,node_esq,node_dir,node_chao
    
def shadowMatrix(plane, lightPos):
    nl = glm.dot(glm.vec3(plane), glm.vec3(lightPos))
    M = glm.mat4(
        glm.vec4(nl + plane.w - lightPos.x * plane.x, -lightPos.y * plane.x, -lightPos.z * plane.x, -lightPos.w * plane.x),
        glm.vec4(-lightPos.x * plane.y, nl + plane.w - lightPos.y * plane.y, -lightPos.z * plane.y, -lightPos.w * plane.y),
        glm.vec4(-lightPos.x * plane.z, -lightPos.y * plane.z, nl + plane.w - lightPos.z * plane.z, -lightPos.w * plane.z),
        glm.vec4(-lightPos.x * plane.w, -lightPos.y * plane.w, -lightPos.z * plane.w, nl + plane.w - lightPos.w * plane.w)
    )
    return M


if __name__ == "__main__":
    main()
