"""
FaultyTerminal background effect — ported from react-bits (DavidHDev/react-bits,
FaultyTerminal-JS-CSS) to vanilla JS + OGL (CDN) for use inside Streamlit.

Original component is React + 'ogl'. Streamlit has no npm/React pipeline, so this
renders the same WebGL shader via a components.v1.html iframe, then re-parents the
canvas onto the top-level document as a fixed, full-viewport background layer
(z-index behind Streamlit's content) so it reads as a page background rather than
a boxed iframe widget.
"""

import streamlit.components.v1 as components

_TEMPLATE = """
<div id="faulty-terminal-src" style="display:none"></div>
<script type="module">
import {{ Renderer, Program, Mesh, Color, Triangle }} from "https://esm.sh/ogl@1.0.11";

const vertexShader = `
attribute vec2 position;
attribute vec2 uv;
varying vec2 vUv;
void main() {{
  vUv = uv;
  gl_Position = vec4(position, 0.0, 1.0);
}}
`;

const fragmentShader = `
precision mediump float;
varying vec2 vUv;
uniform float iTime;
uniform vec3  iResolution;
uniform float uScale;
uniform vec2  uGridMul;
uniform float uDigitSize;
uniform float uScanlineIntensity;
uniform float uGlitchAmount;
uniform float uFlickerAmount;
uniform float uNoiseAmp;
uniform float uChromaticAberration;
uniform float uDither;
uniform float uCurvature;
uniform vec3  uTint;
uniform vec2  uMouse;
uniform float uMouseStrength;
uniform float uUseMouse;
uniform float uPageLoadProgress;
uniform float uUsePageLoadAnimation;
uniform float uBrightness;

float time;

float hash21(vec2 p){{
  p = fract(p * 234.56);
  p += dot(p, p + 34.56);
  return fract(p.x * p.y);
}}

float noise(vec2 p)
{{
  return sin(p.x * 10.0) * sin(p.y * (3.0 + sin(time * 0.090909))) + 0.2;
}}

mat2 rotate(float angle)
{{
  float c = cos(angle);
  float s = sin(angle);
  return mat2(c, -s, s, c);
}}

float fbm(vec2 p)
{{
  p *= 1.1;
  float f = 0.0;
  float amp = 0.5 * uNoiseAmp;

  mat2 modify0 = rotate(time * 0.02);
  f += amp * noise(p);
  p = modify0 * p * 2.0;
  amp *= 0.454545;

  mat2 modify1 = rotate(time * 0.02);
  f += amp * noise(p);
  p = modify1 * p * 2.0;
  amp *= 0.454545;

  mat2 modify2 = rotate(time * 0.08);
  f += amp * noise(p);

  return f;
}}

float pattern(vec2 p, out vec2 q, out vec2 r) {{
  vec2 offset1 = vec2(1.0);
  vec2 offset0 = vec2(0.0);
  mat2 rot01 = rotate(0.1 * time);
  mat2 rot1 = rotate(0.1);

  q = vec2(fbm(p + offset1), fbm(rot01 * p + offset1));
  r = vec2(fbm(rot1 * q + offset0), fbm(q + offset0));
  return fbm(p + r);
}}

float digit(vec2 p){{
    vec2 grid = uGridMul * 15.0;
    vec2 s = floor(p * grid) / grid;
    p = p * grid;
    vec2 q, r;
    float intensity = pattern(s * 0.1, q, r) * 1.3 - 0.03;

    if(uUseMouse > 0.5){{
        vec2 mouseWorld = uMouse * uScale;
        float distToMouse = distance(s, mouseWorld);
        float mouseInfluence = exp(-distToMouse * 8.0) * uMouseStrength * 10.0;
        intensity += mouseInfluence;

        float ripple = sin(distToMouse * 20.0 - iTime * 5.0) * 0.1 * mouseInfluence;
        intensity += ripple;
    }}

    if(uUsePageLoadAnimation > 0.5){{
        float cellRandom = fract(sin(dot(s, vec2(12.9898, 78.233))) * 43758.5453);
        float cellDelay = cellRandom * 0.8;
        float cellProgress = clamp((uPageLoadProgress - cellDelay) / 0.2, 0.0, 1.0);

        float fadeAlpha = smoothstep(0.0, 1.0, cellProgress);
        intensity *= fadeAlpha;
    }}

    p = fract(p);
    p *= uDigitSize;

    float px5 = p.x * 5.0;
    float py5 = (1.0 - p.y) * 5.0;
    float x = fract(px5);
    float y = fract(py5);

    float i = floor(py5) - 2.0;
    float j = floor(px5) - 2.0;
    float n = i * i + j * j;
    float f = n * 0.0625;

    float isOn = step(0.1, intensity - f);
    float brightness = isOn * (0.2 + y * 0.8) * (0.75 + x * 0.25);

    return step(0.0, p.x) * step(p.x, 1.0) * step(0.0, p.y) * step(p.y, 1.0) * brightness;
}}

float onOff(float a, float b, float c)
{{
  return step(c, sin(iTime + a * cos(iTime * b))) * uFlickerAmount;
}}

float displace(vec2 look)
{{
    float y = look.y - mod(iTime * 0.25, 1.0);
    float window = 1.0 / (1.0 + 50.0 * y * y);
    return sin(look.y * 20.0 + iTime) * 0.0125 * onOff(4.0, 2.0, 0.8) * (1.0 + cos(iTime * 60.0)) * window;
}}

vec3 getColor(vec2 p){{

    float bar = step(mod(p.y + time * 20.0, 1.0), 0.2) * 0.4 + 1.0;
    bar *= uScanlineIntensity;

    float displacement = displace(p);
    p.x += displacement;

    if (uGlitchAmount != 1.0) {{
      float extra = displacement * (uGlitchAmount - 1.0);
      p.x += extra;
    }}

    float middle = digit(p);

    const float off = 0.002;
    float sum = digit(p + vec2(-off, -off)) + digit(p + vec2(0.0, -off)) + digit(p + vec2(off, -off)) +
                digit(p + vec2(-off, 0.0)) + digit(p + vec2(0.0, 0.0)) + digit(p + vec2(off, 0.0)) +
                digit(p + vec2(-off, off)) + digit(p + vec2(0.0, off)) + digit(p + vec2(off, off));

    vec3 baseColor = vec3(0.9) * middle + sum * 0.1 * vec3(1.0) * bar;
    return baseColor;
}}

vec2 barrel(vec2 uv){{
  vec2 c = uv * 2.0 - 1.0;
  float r2 = dot(c, c);
  c *= 1.0 + uCurvature * r2;
  return c * 0.5 + 0.5;
}}

void main() {{
    time = iTime * 0.333333;
    vec2 uv = vUv;

    if(uCurvature != 0.0){{
      uv = barrel(uv);
    }}

    vec2 p = uv * uScale;
    vec3 col = getColor(p);

    if(uChromaticAberration != 0.0){{
      vec2 ca = vec2(uChromaticAberration) / iResolution.xy;
      col.r = getColor(p + ca).r;
      col.b = getColor(p - ca).b;
    }}

    col *= uTint;
    col *= uBrightness;

    if(uDither > 0.0){{
      float rnd = hash21(gl_FragCoord.xy);
      col += (rnd - 0.5) * (uDither * 0.003922);
    }}

    gl_FragColor = vec4(col, 1.0);
}}
`;

function hexToRgb(hex) {{
  let h = hex.replace('#', '').trim();
  if (h.length === 3) h = h.split('').map(c => c + c).join('');
  const num = parseInt(h, 16);
  return [((num >> 16) & 255) / 255, ((num >> 8) & 255) / 255, (num & 255) / 255];
}}

const topDoc = window.parent.document;

const existing = topDoc.getElementById('faulty-terminal-bg');
if (existing) existing.remove();

const container = topDoc.createElement('div');
container.id = 'faulty-terminal-bg';
container.style.position = 'fixed';
container.style.inset = '0';
container.style.zIndex = '0';
container.style.pointerEvents = 'none';
container.style.opacity = '{opacity}';
topDoc.body.prepend(container);

const tintVec = hexToRgb('{tint}');
const dpr = Math.min(topDoc.defaultView.devicePixelRatio || 1, 2);

const renderer = new Renderer({{ dpr }});
const gl = renderer.gl;
gl.clearColor(0, 0, 0, 1);

const geometry = new Triangle(gl);
const program = new Program(gl, {{
  vertex: vertexShader,
  fragment: fragmentShader,
  uniforms: {{
    iTime: {{ value: 0 }},
    iResolution: {{ value: new Color(gl.canvas.width, gl.canvas.height, gl.canvas.width / gl.canvas.height) }},
    uScale: {{ value: {scale} }},
    uGridMul: {{ value: new Float32Array([{grid_x}, {grid_y}]) }},
    uDigitSize: {{ value: {digit_size} }},
    uScanlineIntensity: {{ value: {scanline_intensity} }},
    uGlitchAmount: {{ value: {glitch_amount} }},
    uFlickerAmount: {{ value: {flicker_amount} }},
    uNoiseAmp: {{ value: {noise_amp} }},
    uChromaticAberration: {{ value: {chromatic_aberration} }},
    uDither: {{ value: {dither} }},
    uCurvature: {{ value: {curvature} }},
    uTint: {{ value: new Color(tintVec[0], tintVec[1], tintVec[2]) }},
    uMouse: {{ value: new Float32Array([0.5, 0.5]) }},
    uMouseStrength: {{ value: {mouse_strength} }},
    uUseMouse: {{ value: {use_mouse} }},
    uPageLoadProgress: {{ value: {use_page_load} ? 0 : 1 }},
    uUsePageLoadAnimation: {{ value: {use_page_load} }},
    uBrightness: {{ value: {brightness} }}
  }}
}});

const mesh = new Mesh(gl, {{ geometry, program }});

function resize() {{
  renderer.setSize(topDoc.documentElement.clientWidth, topDoc.documentElement.clientHeight);
  program.uniforms.iResolution.value = new Color(gl.canvas.width, gl.canvas.height, gl.canvas.width / gl.canvas.height);
}}
topDoc.defaultView.addEventListener('resize', resize);
resize();

const mouse = {{ x: 0.5, y: 0.5 }};
const smoothMouse = {{ x: 0.5, y: 0.5 }};
if ({use_mouse}) {{
  topDoc.addEventListener('mousemove', (e) => {{
    mouse.x = e.clientX / topDoc.documentElement.clientWidth;
    mouse.y = 1 - e.clientY / topDoc.documentElement.clientHeight;
  }});
}}

const timeOffset = Math.random() * 100;
let loadStart = 0;

function update(t) {{
  requestAnimationFrame(update);
  if ({use_page_load} && loadStart === 0) loadStart = t;

  program.uniforms.iTime.value = (t * 0.001 + timeOffset) * {time_scale};

  if ({use_page_load}) {{
    const progress = Math.min((t - loadStart) / 2000, 1);
    program.uniforms.uPageLoadProgress.value = progress;
  }}

  if ({use_mouse}) {{
    smoothMouse.x += (mouse.x - smoothMouse.x) * 0.08;
    smoothMouse.y += (mouse.y - smoothMouse.y) * 0.08;
    const mu = program.uniforms.uMouse.value;
    mu[0] = smoothMouse.x;
    mu[1] = smoothMouse.y;
  }}

  renderer.render({{ scene: mesh }});
}}
requestAnimationFrame(update);

container.appendChild(gl.canvas);
gl.canvas.style.width = '100%';
gl.canvas.style.height = '100%';
</script>
"""


def render_faulty_terminal(
    scale: float = 1.0,
    grid_mul: tuple = (2, 1),
    digit_size: float = 1.5,
    time_scale: float = 0.3,
    scanline_intensity: float = 0.3,
    glitch_amount: float = 1.0,
    flicker_amount: float = 1.0,
    noise_amp: float = 0.0,
    chromatic_aberration: float = 0.0,
    dither: float = 0.0,
    curvature: float = 0.15,
    tint: str = "#38bdf8",
    mouse_react: bool = True,
    mouse_strength: float = 0.15,
    page_load_animation: bool = True,
    brightness: float = 0.35,
    opacity: float = 0.5,
):
    """Render the FaultyTerminal WebGL background behind the Streamlit app."""
    html = _TEMPLATE.format(
        scale=scale,
        opacity=opacity,
        grid_x=grid_mul[0],
        grid_y=grid_mul[1],
        digit_size=digit_size,
        time_scale=time_scale,
        scanline_intensity=scanline_intensity,
        glitch_amount=glitch_amount,
        flicker_amount=flicker_amount,
        noise_amp=noise_amp,
        chromatic_aberration=chromatic_aberration,
        dither=dither,
        curvature=curvature,
        tint=tint,
        use_mouse="true" if mouse_react else "false",
        mouse_strength=mouse_strength,
        use_page_load="true" if page_load_animation else "false",
        brightness=brightness,
    )
    components.html(html, height=0, width=0)
