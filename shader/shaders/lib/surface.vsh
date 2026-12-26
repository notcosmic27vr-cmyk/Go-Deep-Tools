attribute vec4 mc_Entity;
varying vec2 tc, lm;
varying vec4 col;
varying vec3 pos, nor;
varying float mat;
#include "/lib/common.glsl"
void main() {
    gl_Position = ftransform();
    tc = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy;
    lm = clamp(((gl_TextureMatrix[1] * gl_MultiTexCoord1).xy - 1. / 32.) * 32. / 30., 0., 1.);
    col = gl_Color;
    pos = (gbufferModelViewInverse * (gl_ModelViewMatrix * gl_Vertex)).xyz;
    nor = mat3(gbufferModelViewInverse) * (gl_NormalMatrix * gl_Normal);
#ifdef BLOCKS
    mat = mc_Entity.x;
#else
    mat = 0.;
#endif
}
