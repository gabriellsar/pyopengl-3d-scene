#version 410

uniform vec4 lpos;
uniform vec4 lamb;
uniform vec4 ldif;
uniform vec4 lspe;

uniform vec4 mamb;
uniform vec4 mdif;
uniform vec4 mspe;
uniform float mshi;
uniform sampler2D decal;

in data {
    vec3 v_normal_eye;
    vec3 v_pos_eye;
    vec2 v_texcoord;
} f;

out vec4 fcolor;

void main (void)
{
    vec3 N = normalize(f.v_normal_eye);
    vec3 L;
    if (lpos.w == 0.0) { 
        L = normalize(vec3(lpos));
    } else { 
        L = normalize(vec3(lpos) - f.v_pos_eye);
    }
    vec3 V = normalize(-f.v_pos_eye);
    vec3 R = reflect(-L, N);
    float NdotL = max(dot(N, L), 0.0);
    float RdotV = max(dot(R, V), 0.0);
    vec4 ambient = mamb * lamb;
    vec4 diffuse = mdif * ldif * NdotL;
    vec4 specular = vec4(0.0);
    if (NdotL > 0.0) {
        specular = mspe * lspe * pow(RdotV, mshi);
    }

    vec4 texColor = texture(decal, f.v_texcoord);
    fcolor = (ambient + diffuse) * texColor + specular;
}
