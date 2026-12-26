varying vec2 tc, lm;
varying vec4 col;
varying vec3 pos, nor;
varying float mat;
uniform sampler2D gtexture;
uniform vec4 entityColor;
#include "/lib/common.glsl"
#include "/lib/shadow.glsl"
#ifdef SHADOWS
uniform sampler2D shadowtex1;
float shadowAt(vec3 p, vec3 n, float ndl) {
    float d = length(p);
    if (d > shadowDistance) return 1.;
    p += n * (.05 + .12 * (1. - ndl)) * (1. + d * .03);
    vec3 c = (shadowProjection * (shadowModelView * vec4(p, 1.))).xyz;
    float s = 0., r = 1.2 / float(shadowMapResolution);
    for (int i = 0; i < 4; i++) {
        vec2 o = vec2(i < 2 ? -r : r, (i == 0 || i == 2) ? -r : r);
        vec3 q = shadowWarp(c); q.xy += o; q = q * .5 + .5;
        s += step(q.z - .0004, texture2D(shadowtex1, q.xy).r);
    }
    return mix(s * .25, 1., smoothstep(shadowDistance * .8, shadowDistance, d));
}
#endif
void main() {
#ifdef NO_TEXTURE
    vec4 c = col;
#else
    vec4 c = texture2D(gtexture, tc) * col;
#endif
#ifndef TRANSLUCENT
    if (c.a < .1) discard;
#endif
#ifdef ENTITY
    c.rgb = mix(c.rgb, entityColor.rgb, entityColor.a);
#endif
    Env e = getEnv();
    vec3 al = lin(c.rgb), o;
#ifdef UNLIT
    o = al;
#else
    bool water = mat > 9.5 && mat < 10.5, glow = mat > 19.5 && mat < 20.5;
    if (water) { al = lin(mix(vec3(.10, .42, .50), c.rgb, .25)); c.a = .72; }
  #ifdef PARTICLE
    vec3 n = vec3(0., 1., 0.);
  #else
    vec3 n = normalize(nor + vec3(0., 1e-5, 0.));
  #endif
    vec3 L = toWorld(shadowLightPosition), V = -normalize(pos), sun = vec3(0.);
    float ndl = max(dot(n, L), 0.), sky = lm.y * lm.y, sh = 0.;
    vec3 light = vec3(0.);
  #ifndef NO_SKY
    sh = smoothstep(.25, .75, lm.y);
    #ifdef SHADOWS
    if (sh > 0. && ndl > 0.) sh *= shadowAt(pos, n, ndl);
    #endif
    float h = abs(toWorld(sunPosition).y), dayl = smoothstep(-.12, .15, toWorld(sunPosition).y);
    sun = lin(e.sun) * mix(.35, 1.45, dayl) * smoothstep(.0, .12, h) * sh;
    light = sun * ndl + lin(e.amb) * mix(.8, 2.1, dayl) * sky * (.75 + .25 * n.y);
  #endif
    // cave / minimum light, tinted by the area
    float up = .72 + .28 * n.y + .10 * abs(n.x);
  #ifdef NO_SKY
    light += (lin(e.amb) * 1.5 + .05) * up;
  #else
    light += (lin(e.amb) * .75 + .06) * up * (1. - .8 * sky);
  #endif
    float b = lm.x;
  #ifdef HELD_LIGHT
    float held = float(max(heldBlockLightValue, heldBlockLightValue2));
    b = max(b, clamp((held - length(pos)) / 15., 0., 1.));
  #endif
    vec3 warm = vec3(1., .72, .40) * (b * b * 3.4 + pow(b, 6.) * 1.2);
    light += warm + nightVision * .5;
    o = al * light * BRIGHTNESS;
    // Go Deep block shine: warm band highlight plus edge glow (strength .9, fresnel .35, power 3)
  #ifndef PARTICLE
    float nv = max(dot(n, V), 0.), nh = max(dot(n, normalize(L + V)), 0.);
    float dull = water ? 1. : .22, spec = smoothstep(.5 - .225, .5 + .225, pow(nh, water ? 90. : 24.));
    vec3 shine = vec3(1., .831, .487);
    o += shine * spec * .9 * dull * sun * ndl * SHINE;
    o += (al * .8 + .02) * shine * pow(1. - nv, 3.) * .35 * light * SHINE;
  #endif
    if (glow) o = max(o, al * 1.6);
#endif
#ifndef NO_FOG
    o = applyFog(o, pos, e);
#endif
    /* DRAWBUFFERS:0 */
    gl_FragData[0] = vec4(finish(o, gl_FragCoord.xy), c.a);
}
