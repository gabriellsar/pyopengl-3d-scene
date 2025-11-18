#version 410

in vec4 color;
out vec4 fcolor;

uniform float mopacity;

void main (void)
{
  fcolor = vec4(color.rgb,mopacity);
}

