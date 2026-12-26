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
