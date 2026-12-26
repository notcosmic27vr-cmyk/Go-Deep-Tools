varying vec2 tc; varying float a;
uniform sampler2D gtexture;
void main() { vec4 c = texture2D(gtexture, tc); if (c.a * a < .1) discard; gl_FragData[0] = c; }
