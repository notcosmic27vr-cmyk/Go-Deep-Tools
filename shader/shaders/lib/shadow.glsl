const int shadowMapResolution = 2048; //[1024 2048 4096]
const float shadowDistance = 96.0; //[64.0 96.0 128.0 160.0]
const float sunPathRotation = -30.0;
vec3 shadowWarp(vec3 p) { return vec3(p.xy / (length(p.xy) * .85 + .15), p.z * .25); }
