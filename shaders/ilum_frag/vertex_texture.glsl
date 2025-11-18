#version 410

layout(location = 0) in vec4 coord;
layout(location = 1) in vec3 normal;
layout(location = 3) in vec2 texcoord;

uniform mat4 Mv; 
uniform mat4 Mn; 
uniform mat4 Mvp;

out data {
    vec3 v_normal_eye; 
    vec3 v_pos_eye;    
    vec2 v_texcoord;   
} v;

void main (void) 
{
    v.v_pos_eye = vec3(Mv * coord);
    v.v_normal_eye = normalize(vec3(Mn * vec4(normal, 0.0f)));
    
    v.v_texcoord = texcoord;
    gl_Position = Mvp * coord; 
}
