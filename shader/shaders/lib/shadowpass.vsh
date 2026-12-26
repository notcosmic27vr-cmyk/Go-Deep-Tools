varying vec2 tc; varying float a;
#include "/lib/shadow.glsl"
void main() {
    gl_Position = ftransform();
    gl_Position.xyz = shadowWarp(gl_Position.xyz);
    tc = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy; a = gl_Color.a;
}
