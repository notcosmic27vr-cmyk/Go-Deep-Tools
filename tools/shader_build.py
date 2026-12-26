import os,shutil,zipfile
R='/home/claude/shader/GoDeep-Shader'; S=R+'/shaders/'; shutil.rmtree(R,ignore_errors=True)
def w(p,t): os.makedirs(os.path.dirname(S+p),exist_ok=True); open(S+p,'w').write(t.lstrip('\n'))
w('lib/common.glsl','''
// Go Deep look for Minecraft. Colours come from Go Deep 0.1.7's own environment profiles
// (Env_Surface_Cycle_*, Env_Biome0, Env_Biome1); the shader code itself is a remake.
#define FOG_AMOUNT 0.85 //[0.0 0.25 0.4 0.55 0.7 0.85 1.0]
#define FOG_DISTANCE 1.0 //[0.5 0.75 1.0 1.5 2.0 3.0]
#define BRIGHTNESS 1.0 //[0.6 0.8 1.0 1.25 1.5 2.0]
#define SHINE 1.0 //[0.0 0.5 1.0 1.5 2.0]
#define CAVE_COLORS
#define HELD_LIGHT
#define SHADOWS
#ifdef NO_SKY
#undef SHADOWS
#endif

uniform mat4 gbufferModelView, gbufferModelViewInverse, shadowModelView, shadowProjection;
uniform vec3 cameraPosition, sunPosition, shadowLightPosition;
uniform ivec2 eyeBrightnessSmooth;
uniform int isEyeInWater, heldBlockLightValue, heldBlockLightValue2;
uniform float far, nightVision, blindness, frameTimeCounter;

vec3 lin(vec3 c) { return pow(max(c, 0.0), vec3(2.2)); }
vec3 gam(vec3 c) { return pow(max(c, 0.0), vec3(1.0 / 2.2)); }
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

struct Env { vec3 fogNear, fogMid, fogFar, top, hor, cloud, sun, amb; float detail, end; };

Env mixEnv(Env a, Env b, float t) {
    return Env(mix(a.fogNear, b.fogNear, t), mix(a.fogMid, b.fogMid, t), mix(a.fogFar, b.fogFar, t), mix(a.top, b.top, t), mix(a.hor, b.hor, t),
        mix(a.cloud, b.cloud, t), mix(a.sun, b.sun, t), mix(a.amb, b.amb, t), mix(a.detail, b.detail, t), mix(a.end, b.end, t));
}

vec3 toWorld(vec3 v) { return normalize(mat3(gbufferModelViewInverse) * v); }

// One Go Deep metre is two blocks, so every distance is doubled.
Env getEnv() {
    Env teal = Env(vec3(.161, .305, .284), vec3(.186, .350, .328), vec3(.216, .400, .375), vec3(.161, .305, .284), vec3(.216, .400, .375),
        vec3(.216, .400, .375), vec3(1., .949, .851), vec3(.298, .400, .600) * 1.10, 64., 128.);
    Env purple = Env(vec3(.222, .186, .434), vec3(.473, .292, .925), vec3(.666, .290, .708), vec3(.222, .186, .434), vec3(.666, .290, .708),
        vec3(.666, .290, .708), vec3(.785, .684, 1.), vec3(.497, .300, .896), 64., 96.);
#if defined NETHER
    // Bear Cave profile: Go Deep's warm, dark one
    return Env(vec3(.099, .068, .055), vec3(.149, .098, .087), vec3(.230, .130, .096), vec3(.099, .068, .055), vec3(.230, .130, .096),
        vec3(.17, .116, .096), vec3(1., .892, .851), vec3(.698, .371, .227) * 1.25, 96., 160.);
#elif defined END
    // Shark Arena profile
    return Env(vec3(.099, .064, .199), vec3(.184, .118, .364), vec3(.333, .215, .652), vec3(.099, .064, .199), vec3(.333, .215, .652),
        vec3(.333, .215, .652), vec3(.784, .682, 1.), vec3(.498, .302, .898) * 1.25, 96., 256.);
#else
    Env day = Env(vec3(.309, .447, .550), vec3(.396, .569, .700), vec3(.420, .655, .831), vec3(.251, .520, .722), vec3(.470, .766, 1.),
        vec3(.505, .730, .902), vec3(1., .949, .851), vec3(.298, .400, .600), 64., 256.);
    Env dusk = Env(vec3(.340, .234, .193), vec3(.434, .299, .247), vec3(.519, .355, .291), vec3(.322, .286, .376), vec3(.886, .506, .349),
        vec3(.886, .629, .521), vec3(.886, .506, .349), vec3(.44, .40, .46), 64., 256.);
    Env night = Env(vec3(.050, .209, .255), vec3(.057, .245, .298), vec3(.073, .301, .369), vec3(.102, .231, .267), vec3(.145, .325, .369),
        vec3(.200, .358, .400), vec3(.30, .46, .56), vec3(.25, .36, .50), 64., 256.);
    float h = toWorld(sunPosition).y;
    Env e = mixEnv(night, dusk, smoothstep(-.16, -.01, h));
    e = mixEnv(e, day, smoothstep(.03, .28, h));
  #ifdef CAVE_COLORS
    float under = (1. - smoothstep(.05, .5, float(eyeBrightnessSmooth.y) / 240.)) * (1. - smoothstep(62., 90., cameraPosition.y));
    e = mixEnv(e, mixEnv(purple, teal, smoothstep(-24., 16., cameraPosition.y)), under);
  #endif
    return e;
#endif
}

// Go Deep's fog ramp: things lose detail into a dark near colour, then fade up to the far colour.
vec3 applyFog(vec3 c, vec3 pos, Env e) {
    float d = length(pos);
    float end = min(e.end * FOG_DISTANCE, max(far, 48.)), detail = min(e.detail * FOG_DISTANCE, end * .7);
    if (isEyeInWater == 1) { e.fogNear = vec3(.078, .183, .248); e.fogMid = vec3(.114, .262, .362); e.fogFar = vec3(.149, .401, .467); detail = 20.; end = 56.; }
    if (isEyeInWater == 2) { e.fogNear = e.fogMid = e.fogFar = vec3(.95, .38, .08); detail = 1.; end = 3.; }
    if (isEyeInWater == 3) { e.fogNear = e.fogMid = e.fogFar = vec3(.75, .87, .95); detail = 1.; end = 3.; }
    float t = clamp(d / end, 0., 1.);
    vec3 f = mix(lin(e.fogNear), lin(e.fogMid), smoothstep(0., .5, t));
    f = mix(f, lin(e.fogFar), smoothstep(.45, 1., t));
    float x = d / detail, a = 1. - exp(-x * x * 1.1);
    a *= isEyeInWater == 0 ? FOG_AMOUNT : 1.;
    a = max(a, smoothstep(.8, 1., t));
    c = mix(c, f, a);
    return mix(c, vec3(0.), blindness * smoothstep(1., 6., d));
}

vec3 finish(vec3 c, vec2 frag) {
    c = mix(c, 1. - exp(-c * 1.25), .5);           // soft highlights
    return gam(c) + (hash(frag) - .5) / 255.;      // dither hides fog banding
}
''')
w('lib/shadow.glsl','''
const int shadowMapResolution = 2048; //[1024 2048 4096]
const float shadowDistance = 96.0; //[64.0 96.0 128.0 160.0]
const float sunPathRotation = -30.0;
vec3 shadowWarp(vec3 p) { return vec3(p.xy / (length(p.xy) * .85 + .15), p.z * .25); }
''')
w('lib/surface.vsh','''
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
''')
w('lib/surface.fsh','''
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
''')
w('lib/sky.vsh','''
varying vec2 uv;
void main() { gl_Position = ftransform(); uv = gl_MultiTexCoord0.xy; }
''')
w('lib/sky.fsh','''
varying vec2 uv;
uniform sampler2D colortex0, depthtex0;
uniform mat4 gbufferProjectionInverse;
#include "/lib/common.glsl"
float cell(vec2 p) { return hash(floor(p)); }
float cloudAt(vec2 p) {               // chunky clouds: big cells knocked back by smaller ones
    vec2 q = p / 5.;
    float c = cell(q), near = max(max(cell(q + vec2(.45, 0.)), cell(q - vec2(.45, 0.))), max(cell(q + vec2(0., .3)), cell(q - vec2(0., .3))));
    return max(step(.80, c), step(.86, near));
}
void main() {
    vec4 c = texture2D(colortex0, uv);
    if (texture2D(depthtex0, uv).r >= 1.) {
        vec4 v = gbufferProjectionInverse * vec4(uv * 2. - 1., 1., 1.);
        vec3 d = toWorld(v.xyz / v.w);
        Env e = getEnv();
        vec3 s = mix(lin(e.fogFar), lin(e.hor), smoothstep(-.02, .10, d.y));
        s = mix(s, lin(e.top), pow(clamp(d.y / .65, 0., 1.), .75));
#if !defined NETHER && !defined END
        vec3 S = toWorld(sunPosition);
        float open = smoothstep(.0, .06, d.y), dark = 1. - smoothstep(-.12, .12, S.y);
        // stars: little squares
        vec3 a = abs(d); vec2 g = a.y > max(a.x, a.z) ? d.xz / a.y : a.x > a.z ? d.yz / a.x : d.xy / a.z;
        g *= 70.; vec2 q = abs(fract(g) - .5);
        float star = step(.985, cell(g + (a.y > max(a.x, a.z) ? 0. : a.x > a.z ? 200. : 400.))) * step(max(q.x, q.y), .14);
        s += vec3(.55, .8, .85) * star * dark * open;
        // blocky sun and moon
        vec3 X = normalize(cross(S, vec3(0., .001, 1.))), Y = cross(X, S);
        for (int i = 0; i < 2; i++) {
            float sg = i == 0 ? 1. : -1., z = dot(d, S) * sg;
            if (z <= 0.) continue;
            vec2 p = abs(vec2(dot(d, X), dot(d, Y)) / z);
            float m = max(max(p.x, p.y), (p.x + p.y) * .78), size = i == 0 ? .085 : .06;
            vec3 k = i == 0 ? lin(e.sun) * 1.3 + .15 : vec3(.62, .85, .88);
            s += k * .22 * exp(-max(m - size, 0.) * 14.) * open;
            s = mix(s, k, step(m, size) * open);
        }
        // clouds
        if (d.y > .02) {
            vec2 p = d.xz / d.y * 9. + cameraPosition.xz * .012 + frameTimeCounter * .03;
            float k = cloudAt(p) * smoothstep(.05, .22, d.y);
            s = mix(s, lin(e.cloud) * (1.1 - .12 * cell(p / 5.)), k * .85);
        }
#endif
        if (isEyeInWater == 1) s = lin(vec3(.149, .401, .467));
        if (isEyeInWater == 2) s = lin(vec3(.95, .38, .08));
        if (isEyeInWater == 3) s = lin(vec3(.75, .87, .95));
        s *= 1. - blindness;
        c = vec4(finish(s, gl_FragCoord.xy), 1.);
    }
    /* DRAWBUFFERS:0 */
    gl_FragData[0] = c;
}
''')
w('lib/shadowpass.vsh','''
varying vec2 tc; varying float a;
#include "/lib/shadow.glsl"
void main() {
    gl_Position = ftransform();
    gl_Position.xyz = shadowWarp(gl_Position.xyz);
    tc = (gl_TextureMatrix[0] * gl_MultiTexCoord0).xy; a = gl_Color.a;
}
''')
w('lib/shadowpass.fsh','''
varying vec2 tc; varying float a;
uniform sampler2D gtexture;
void main() { vec4 c = texture2D(gtexture, tc); if (c.a * a < .1) discard; gl_FragData[0] = c; }
''')
w('lib/none.vsh','void main() { gl_Position = vec4(-10.); }\n'); w('lib/none.fsh','void main() { discard; }\n')
P={'gbuffers_basic':'NO_TEXTURE PARTICLE UNLIT','gbuffers_textured':'PARTICLE','gbuffers_textured_lit':'PARTICLE','gbuffers_terrain':'BLOCKS','gbuffers_water':'BLOCKS TRANSLUCENT',
'gbuffers_entities':'ENTITY','gbuffers_block':'','gbuffers_hand':'HAND','gbuffers_hand_water':'HAND TRANSLUCENT','gbuffers_weather':'PARTICLE TRANSLUCENT',
'gbuffers_beaconbeam':'UNLIT TRANSLUCENT','gbuffers_spidereyes':'UNLIT TRANSLUCENT ENTITY','gbuffers_armor_glint':'UNLIT TRANSLUCENT NO_FOG'}
for d,x in (('',''),('world-1/','NETHER NO_SKY'),('world1/','END NO_SKY')):
    def f(n,lib,defs=''):
        for e in ('vsh','fsh'): w(f'{d}{n}.{e}','#version 120\n'+''.join(f'#define {k}\n' for k in (x+' '+defs).split())+f'#include "/lib/{lib}.{e}"\n')
    for n,k in P.items(): f(n,'surface',k)
    f('deferred','sky'); f('gbuffers_skybasic','none'); f('gbuffers_skytextured','none')
    if not d: f('shadow','shadowpass')
glow='torch wall_torch soul_torch soul_wall_torch copper_torch copper_wall_torch lantern soul_lantern glowstone sea_lantern shroomlight jack_o_lantern end_rod ochre_froglight verdant_froglight pearlescent_froglight fire soul_fire lava flowing_lava'.split()
w('block.properties','block.10=minecraft:water minecraft:flowing_water\nblock.20='+' '.join('minecraft:'+g for g in glow)+' yeepmod:lantern yeepmod:torch yeepmod:wall_torch\n')
w('shaders.properties','''
clouds=off
sun=false
moon=false
stars=false
vignette=false
underwaterOverlay=false
oldLighting=false
oldHandLight=false
dynamicHandLight=true
shadowTranslucent=false
sliders=FOG_AMOUNT FOG_DISTANCE BRIGHTNESS SHINE shadowDistance shadowMapResolution
screen=FOG_AMOUNT FOG_DISTANCE BRIGHTNESS SHINE CAVE_COLORS HELD_LIGHT SHADOWS <empty> shadowMapResolution shadowDistance
''')
w('lang/en_us.lang','''
option.FOG_AMOUNT=Fog Amount
option.FOG_AMOUNT.comment=How much the fog hides distant blocks. 0 leaves only the edge of the world foggy.
option.FOG_DISTANCE=Fog Distance
option.BRIGHTNESS=Brightness
option.BRIGHTNESS.comment=Turn this up if caves are too dark.
option.SHINE=Block Shine
option.CAVE_COLORS=Cave Colors
option.CAVE_COLORS.comment=Teal caves near the surface, purple caves deep down.
option.HELD_LIGHT=Held Light
option.HELD_LIGHT.comment=Torches and lanterns light the area around you while you hold them.
option.SHADOWS=Shadows
option.shadowMapResolution=Shadow Quality
option.shadowDistance=Shadow Distance
''')
