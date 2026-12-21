
import streamlit as st
import streamlit.components.v1 as components

st.markdown("""
<style>
.stApp {
    background: #030304;
    color: #eee8ef;
}
.block-container {
    max-width: 1500px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}
.universe-heading {
    color: #f0e8f0;
    font-size: 2rem;
    letter-spacing: 5px;
    font-weight: 300;
    margin-bottom: 0;
}
.universe-subtitle {
    color: #9b8299;
    font-size: 11px;
    letter-spacing: 4px;
    margin-top: 5px;
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="universe-heading">THE UNIVERSE EXPLORER</div>
<div class="universe-subtitle">
EXOPLANETARY SYSTEMS · INTERACTIVE 3D OBSERVATORY
</div>
""", unsafe_allow_html=True)

html = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">

<style>
* { box-sizing: border-box; }

html, body {
    margin: 0;
    padding: 0;
    width: 100%;
    background: #030304;
    font-family: Arial, sans-serif;
}

#universe {
    width: 100%;
    height: 720px;
    position: relative;
    overflow: hidden;
    background: radial-gradient(
        ellipse at 50% 48%,
        #17101b 0%,
        #08070c 42%,
        #030304 100%
    );
}

canvas { display: block; }

#top-hud {
    position: absolute;
    top: 24px;
    left: 28px;
    z-index: 5;
    pointer-events: none;
}

#system-name {
    color: #f1e8f1;
    font-size: 21px;
    font-weight: 300;
    letter-spacing: 5px;
}

#system-description {
    color: #a58ba6;
    font-size: 10px;
    letter-spacing: 3px;
    margin-top: 8px;
}

#bottom-hud {
    position: absolute;
    bottom: 22px;
    left: 28px;
    z-index: 5;
    color: #927d92;
    font-size: 9px;
    letter-spacing: 1.5px;
    line-height: 1.6;
    max-width: 30%;
    pointer-events: none;
}

#controls {
    position: absolute;
    top: 20px;
    right: 22px;
    z-index: 10;
    display: flex;
    gap: 8px;
    align-items: center;
}

select, button {
    background: rgba(12, 10, 16, .9);
    border: 1px solid rgba(190, 150, 190, .35);
    color: #e7dce9;
    padding: 10px 13px;
    font-size: 10px;
    letter-spacing: 1px;
    outline: none;
    cursor: pointer;
}

select:hover, button:hover {
    border-color: #c59ac5;
}

#planet-info {
    position: absolute;
    right: 24px;
    bottom: 22px;
    z-index: 5;
    text-align: right;
    pointer-events: none;
    max-width: 30%;
}

#planet-title {
    color: #e9dfea;
    font-size: 13px;
    letter-spacing: 3px;
}

#planet-detail {
    color: #9b8299;
    font-size: 9px;
    letter-spacing: 1.5px;
    margin-top: 7px;
    line-height: 1.5;
}

#hint {
    position: absolute;
    left: 50%;
    bottom: 58px;
    transform: translateX(-50%);
    z-index: 5;
    color: #766a79;
    font-size: 8px;
    letter-spacing: 1.2px;
    white-space: nowrap;
    pointer-events: none;
}

@media(max-width: 700px) {
    #controls {
        top: 75px;
        left: 20px;
        right: auto;
    }

    #system-name { font-size: 16px; }

    #system-description {
        font-size: 8px;
        letter-spacing: 2px;
    }

    #bottom-hud {
        font-size: 8px;
        max-width: 65%;
        left: 18px;
    }

    #planet-info, #hint { display: none; }
}
</style>
</head>

<body>
<div id="universe">

    <div id="top-hud">
        <div id="system-name">WASP-18</div>
        <div id="system-description">
            ULTRA-HOT JUPITER · F-TYPE HOST STAR
        </div>
    </div>

    <div id="controls">
        <select id="system-select">
            <option value="wasp">WASP-18</option>
            <option value="trappist">TRAPPIST-1</option>
            <option value="kepler">KEPLER-16</option>
        </select>
        <button id="pause-button">PAUSE</button>
    </div>

    <div id="bottom-hud">
        EXO-SCOPE / LIVE 3D ORBITAL VISUALIZATION
    </div>

    <div id="planet-info">
        <div id="planet-title">WASP-18 b</div>
        <div id="planet-detail">ULTRA-HOT GAS GIANT</div>
    </div>

    <div id="hint">
        DRAG TO ROTATE · SCROLL THE PAGE TO CONTINUE
    </div>

</div>

<script type="importmap">
{
    "imports": {
        "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
        "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
    }
}
</script>

<script type="module">
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const container = document.getElementById("universe");

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x030304, 0.008);

const camera = new THREE.PerspectiveCamera(
    45,
    container.clientWidth / container.clientHeight,
    0.1,
    250
);

camera.position.set(0, 8, 17);

const renderer = new THREE.WebGLRenderer({
    antialias: true,
    alpha: true
});

renderer.setSize(container.clientWidth, container.clientHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;

container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.045;
controls.enableZoom = false;
controls.enablePan = false;
controls.minDistance = 5;
controls.maxDistance = 35;

scene.add(new THREE.AmbientLight(0x5c526b, 0.38));

const fillLight = new THREE.PointLight(0x706080, 16, 70);
fillLight.position.set(-8, 5, -8);
scene.add(fillLight);

const universeGroup = new THREE.Group();
scene.add(universeGroup);

let activeGroup = null;
let animationItems = [];
let binaryStars = [];
let paused = false;
let elapsed = 0;

const clock = new THREE.Clock();

function randomRange(min, max) {
    return min + Math.random() * (max - min);
}

function makeCanvasTexture(drawFunction, size = 1024) {
    const canvas = document.createElement("canvas");
    canvas.width = size;
    canvas.height = size;

    const ctx = canvas.getContext("2d");
    drawFunction(ctx, size);

    const texture = new THREE.CanvasTexture(canvas);
    texture.colorSpace = THREE.SRGBColorSpace;

    return texture;
}

// STAR TEXTURES

function createStarTexture(baseColor, hotColor) {
    return makeCanvasTexture((ctx, size) => {
        const gradient = ctx.createLinearGradient(0, 0, 0, size);

        gradient.addColorStop(0, hotColor);
        gradient.addColorStop(0.5, baseColor);
        gradient.addColorStop(1, hotColor);

        ctx.fillStyle = gradient;
        ctx.fillRect(0, 0, size, size);

        for (let i = 0; i < 16000; i++) {
            const x = Math.random() * size;
            const y = Math.random() * size;
            const r = randomRange(0.4, 3.5);

            ctx.beginPath();
            ctx.arc(x, y, r, 0, Math.PI * 2);

            ctx.fillStyle = Math.random() > 0.5
                ? "rgba(255,245,220,0.12)"
                : "rgba(90,35,20,0.12)";

            ctx.fill();
        }

        for (let i = 0; i < 150; i++) {
            const x = Math.random() * size;
            const y = Math.random() * size;
            const r = randomRange(10, 45);

            const glow = ctx.createRadialGradient(x, y, 0, x, y, r);
            glow.addColorStop(0, "rgba(255,220,170,0.17)");
            glow.addColorStop(1, "rgba(255,150,100,0)");

            ctx.fillStyle = glow;
            ctx.fillRect(x-r, y-r, r*2, r*2);
        }
    });
}

function createGlowTexture(inner, outer) {
    return makeCanvasTexture((ctx, size) => {
        const g = ctx.createRadialGradient(
            size/2, size/2, size*0.03,
            size/2, size/2, size*0.5
        );

        g.addColorStop(0, inner);
        g.addColorStop(0.2, outer);
        g.addColorStop(0.55, "rgba(150,90,130,0.16)");
        g.addColorStop(1, "rgba(80,30,80,0)");

        ctx.fillStyle = g;
        ctx.fillRect(0, 0, size, size);
    }, 512);
}

function createStar(parent, config) {
    const group = new THREE.Group();
    parent.add(group);

    const texture = createStarTexture(config.surface, config.hot);

    const star = new THREE.Mesh(
        new THREE.SphereGeometry(config.radius, 96, 96),
        new THREE.MeshBasicMaterial({ map: texture })
    );

    group.add(star);

    const glowTexture = createGlowTexture(
        config.glowInner,
        config.glowOuter
    );

    [3.2, 4.2, 5.4].forEach((size, i) => {
        const sprite = new THREE.Sprite(
            new THREE.SpriteMaterial({
                map: glowTexture,
                color: config.glowColor,
                transparent: true,
                opacity: [0.5, 0.24, 0.12][i],
                depthWrite: false,
                blending: THREE.AdditiveBlending
            })
        );

        sprite.scale.set(
            config.radius * size,
            config.radius * size,
            1
        );

        group.add(sprite);
    });

    const shell = new THREE.Mesh(
        new THREE.SphereGeometry(config.radius * 1.035, 64, 64),
        new THREE.MeshBasicMaterial({
            color: config.glowColor,
            transparent: true,
            opacity: 0.12,
            side: THREE.BackSide
        })
    );

    group.add(shell);

    const light = new THREE.PointLight(
        config.lightColor,
        config.lightIntensity,
        config.lightDistance
    );

    group.add(light);

    return { group, star, light, config };
}

// WASP-18 STELLAR PROMINENCES

function addProminence(parent, radius, color, angle, height) {
    const curve = new THREE.QuadraticBezierCurve3(
        new THREE.Vector3(
            Math.cos(angle) * radius,
            0,
            Math.sin(angle) * radius
        ),
        new THREE.Vector3(
            Math.cos(angle) * (radius + height),
            height * 1.7,
            Math.sin(angle) * (radius + height)
        ),
        new THREE.Vector3(
            Math.cos(angle + 0.28) * radius,
            height * 0.1,
            Math.sin(angle + 0.28) * radius
        )
    );

    const geometry = new THREE.BufferGeometry().setFromPoints(
        curve.getPoints(50)
    );

    const material = new THREE.LineBasicMaterial({
        color,
        transparent: true,
        opacity: 0.65
    });

    const arc = new THREE.Line(geometry, material);
    parent.add(arc);

    return arc;
}

function addWaspEffects(starObject) {
    const r = starObject.config.radius;

    const arcs = [
        addProminence(starObject.group, r*1.02, 0xffa06e, 0.2, 0.8),
        addProminence(starObject.group, r*1.01, 0xffd0a0, 2.5, 0.55),
        addProminence(starObject.group, r*1.02, 0xe68bb3, 4.4, 0.7)
    ];

    arcs.forEach((arc, index) => {
        animationItems.push({
            type: "arc",
            object: arc,
            phase: index * 1.7
        });
    });
}

// PLANET TEXTURES

function createGasTexture() {
    return makeCanvasTexture((ctx, size) => {
        const gradient = ctx.createLinearGradient(0, 0, 0, size);

        gradient.addColorStop(0, "#b98b82");
        gradient.addColorStop(0.2, "#5b343e");
        gradient.addColorStop(0.42, "#d19a8b");
        gradient.addColorStop(0.55, "#442b3b");
        gradient.addColorStop(0.72, "#a66c6e");
        gradient.addColorStop(1, "#382735");

        ctx.fillStyle = gradient;
        ctx.fillRect(0, 0, size, size);

        for (let i = 0; i < 90; i++) {
            const y = randomRange(0, size);
            const h = randomRange(2, 20);

            ctx.fillStyle = Math.random() > 0.5
                ? "rgba(255,210,190,0.13)"
                : "rgba(20,10,25,0.18)";

            ctx.fillRect(0, y, size, h);
        }

        for (let i = 0; i < 22; i++) {
            const x = randomRange(0, size);
            const y = randomRange(0, size);
            const r = randomRange(12, 50);

            ctx.beginPath();
            ctx.ellipse(x, y, r*2, r, 0, 0, Math.PI*2);
            ctx.fillStyle = "rgba(230,170,150,0.13)";
            ctx.fill();
        }
    });
}

function createRockyTexture(colors, craterCount = 100) {
    return makeCanvasTexture((ctx, size) => {
        ctx.fillStyle = colors[0];
        ctx.fillRect(0, 0, size, size);

        for (let i = 0; i < 9000; i++) {
            const x = Math.random() * size;
            const y = Math.random() * size;
            const r = randomRange(1, 8);

            ctx.beginPath();
            ctx.arc(x, y, r, 0, Math.PI*2);

            ctx.fillStyle = colors[
                Math.floor(Math.random() * colors.length)
            ];

            ctx.globalAlpha = randomRange(0.08, 0.35);
            ctx.fill();
        }

        ctx.globalAlpha = 1;

        for (let i = 0; i < craterCount; i++) {
            const x = randomRange(0, size);
            const y = randomRange(0, size);
            const r = randomRange(3, 28);

            const crater = ctx.createRadialGradient(
                x-r*0.25, y-r*0.25, r*0.05,
                x, y, r
            );

            crater.addColorStop(0, "rgba(10,8,10,0.5)");
            crater.addColorStop(0.65, "rgba(20,15,20,0.25)");
            crater.addColorStop(0.85, "rgba(220,200,190,0.22)");
            crater.addColorStop(1, "rgba(20,15,20,0.04)");

            ctx.fillStyle = crater;
            ctx.beginPath();
            ctx.arc(x, y, r, 0, Math.PI*2);
            ctx.fill();
        }
    });
}

function addAtmosphere(planet, radius, color, opacity = 0.16) {
    const atmosphere = new THREE.Mesh(
        new THREE.SphereGeometry(radius*1.045, 64, 64),
        new THREE.MeshBasicMaterial({
            color,
            transparent: true,
            opacity,
            side: THREE.BackSide,
            blending: THREE.AdditiveBlending
        })
    );

    planet.add(atmosphere);
}

function createPlanet(parent, data) {
    const orbitGroup = new THREE.Group();
    parent.add(orbitGroup);

    const texture = data.kind === "gas"
        ? createGasTexture()
        : createRockyTexture(data.colors, data.craters || 100);

    const planet = new THREE.Mesh(
        new THREE.SphereGeometry(data.radius, 64, 64),
        new THREE.MeshStandardMaterial({
            map: texture,
            roughness: data.kind === "gas" ? 0.85 : 1,
            metalness: 0.02
        })
    );

    orbitGroup.add(planet);

    addAtmosphere(
        planet,
        data.radius,
        data.atmosphere || 0x9a718e,
        data.atmosphereOpacity || 0.13
    );

    createOrbit(
        parent,
        data.orbit,
        data.orbitColor || 0x74556f,
        0.36
    );

    animationItems.push({
        type: "planet",
        object: planet,
        orbitGroup,
        orbit: data.orbit,
        angle: data.angle || 0,
        speed: data.speed || 0.2,
        tilt: data.tilt || 0
    });

    orbitGroup.position.set(
        data.orbit * Math.cos(data.angle || 0),
        data.tilt || 0,
        data.orbit * Math.sin(data.angle || 0)
    );

    planet.rotation.z = data.axialTilt || 0.1;

    return planet;
}

// STAR FIELD

function createStarField(parent) {
    const positions = [];
    const colors = [];

    for (let i = 0; i < 6500; i++) {
        const radius = randomRange(24, 95);
        const theta = Math.random() * Math.PI * 2;
        const phi = Math.acos(randomRange(-1, 1));

        positions.push(
            radius * Math.sin(phi) * Math.cos(theta),
            radius * Math.cos(phi),
            radius * Math.sin(phi) * Math.sin(theta)
        );

        const tint = Math.random();

        if (tint > 0.92) {
            colors.push(0.85, 0.65, 0.8);
        } else if (tint > 0.78) {
            colors.push(0.65, 0.72, 1);
        } else {
            colors.push(0.8, 0.8, 0.85);
        }
    }

    const geometry = new THREE.BufferGeometry();

    geometry.setAttribute(
        "position",
        new THREE.Float32BufferAttribute(positions, 3)
    );

    geometry.setAttribute(
        "color",
        new THREE.Float32BufferAttribute(colors, 3)
    );

    const material = new THREE.PointsMaterial({
        size: 0.095,
        vertexColors: true,
        transparent: true,
        opacity: 0.85,
        sizeAttenuation: true
    });

    parent.add(new THREE.Points(geometry, material));
}

// ORBIT PATHS

function createOrbit(parent, radius, color = 0x70536f, opacity = 0.35) {
    const points = [];
    const segments = 240;

    for (let i = 0; i <= segments; i++) {
        const angle = (i / segments) * Math.PI * 2;

        points.push(new THREE.Vector3(
            Math.cos(angle) * radius,
            0,
            Math.sin(angle) * radius
        ));
    }

    const geometry = new THREE.BufferGeometry().setFromPoints(points);

    const material = new THREE.LineBasicMaterial({
        color,
        transparent: true,
        opacity
    });

    const line = new THREE.LineLoop(geometry, material);
    parent.add(line);

    return line;
}

// RESET SYSTEM

function clearSystem() {
    if (activeGroup) {
        universeGroup.remove(activeGroup);

        activeGroup.traverse(object => {
            if (object.geometry) object.geometry.dispose();

            if (object.material) {
                if (Array.isArray(object.material)) {
                    object.material.forEach(m => {
                        if (m.map) m.map.dispose();
                        m.dispose();
                    });
                } else {
                    if (object.material.map) object.material.map.dispose();
                    object.material.dispose();
                }
            }
        });
    }

    activeGroup = new THREE.Group();
    universeGroup.add(activeGroup);

    animationItems = [];
    binaryStars = [];
    elapsed = 0;
}

// WASP-18

function buildWasp() {
    clearSystem();

    document.getElementById("system-name").textContent = "WASP-18";
    document.getElementById("system-description").textContent =
        "ULTRA-HOT JUPITER · F-TYPE HOST STAR";
    document.getElementById("planet-title").textContent = "WASP-18 b";
    document.getElementById("planet-detail").textContent =
        "ULTRA-HOT GAS GIANT";

    const star = createStar(activeGroup, {
        radius: 1.35,
        surface: "#f6a66e",
        hot: "#fff0cf",
        glowInner: "rgba(255,220,170,0.9)",
        glowOuter: "rgba(255,120,75,0.5)",
        glowColor: 0xff9b76,
        lightColor: 0xffc18b,
        lightIntensity: 115,
        lightDistance: 55
    });

    addWaspEffects(star);

    createPlanet(activeGroup, {
        radius: 0.72,
        orbit: 5.3,
        speed: 0.24,
        angle: 0.6,
        kind: "gas",
        atmosphere: 0xb77b91,
        atmosphereOpacity: 0.2,
        orbitColor: 0x98627e
    });

    camera.position.set(0, 7.5, 16.5);
    controls.target.set(0, 0, 0);
    controls.update();
}

// TRAPPIST-1

function buildTrappist() {
    clearSystem();

    document.getElementById("system-name").textContent = "TRAPPIST-1";
    document.getElementById("system-description").textContent =
        "ULTRA-COOL RED DWARF · SEVEN TERRESTRIAL WORLDS";
    document.getElementById("planet-title").textContent =
        "TRAPPIST-1 SYSTEM";
    document.getElementById("planet-detail").textContent =
        "SEVEN KNOWN PLANETS · COMPACT ORBITAL SYSTEM";

    createStar(activeGroup, {
        radius: 0.72,
        surface: "#d65c37",
        hot: "#ffb477",
        glowInner: "rgba(255,160,100,0.8)",
        glowOuter: "rgba(190,55,35,0.45)",
        glowColor: 0xd95e4b,
        lightColor: 0xff8b63,
        lightIntensity: 70,
        lightDistance: 30
    });

    const planets = [
        {
            radius: 0.19, orbit: 1.65, speed: 0.62,
            colors: ["#765044", "#a9785c", "#3c2928"],
            atmosphere: 0xc47e62, craters: 120
        },
        {
            radius: 0.22, orbit: 2.25, speed: 0.49,
            colors: ["#665d59", "#aaa09a", "#393436"],
            atmosphere: 0xa99b9c, craters: 100
        },
        {
            radius: 0.16, orbit: 2.85, speed: 0.39,
            colors: ["#6f5046", "#b77f68", "#302725"],
            atmosphere: 0xd18c79, craters: 90
        },
        {
            radius: 0.21, orbit: 3.45, speed: 0.32,
            colors: ["#77706a", "#b5a99b", "#37302e"],
            atmosphere: 0xb7a4a0, craters: 130
        },
        {
            radius: 0.24, orbit: 4.05, speed: 0.27,
            colors: ["#4d5657", "#7f9290", "#263337"],
            atmosphere: 0x7fa4a2, craters: 80
        },
        {
            radius: 0.25, orbit: 4.7, speed: 0.22,
            colors: ["#62534b", "#a58d7c", "#302a28"],
            atmosphere: 0xb18d83, craters: 115
        },
        {
            radius: 0.13, orbit: 5.35, speed: 0.18,
            colors: ["#554a48", "#8c7970", "#282323"],
            atmosphere: 0x9b7775, craters: 100
        }
    ];

    planets.forEach((p, index) => {
        createPlanet(activeGroup, {
            ...p,
            kind: "rocky",
            angle: index * 0.85,
            tilt: randomRange(-0.06, 0.06),
            orbitColor: 0x694c69,
            atmosphereOpacity: 0.12
        });
    });

    camera.position.set(0, 10, 18);
    controls.target.set(0, 0, 0);
    controls.update();
}

// KEPLER-16

function buildKepler() {
    clearSystem();

    document.getElementById("system-name").textContent = "KEPLER-16";
    document.getElementById("system-description").textContent =
        "ECLIPSING BINARY · CIRCUMBINARY PLANET";
    document.getElementById("planet-title").textContent = "KEPLER-16 b";
    document.getElementById("planet-detail").textContent =
        "SATURN-SIZED PLANET · ORBITS TWO STARS";

    const binaryGroup = new THREE.Group();
    activeGroup.add(binaryGroup);

    // Visual simplification: primary star stays fixed.
    // Only the smaller companion star revolves around it.

    const secondaryOrbit = 1.55;

    createOrbit(binaryGroup, secondaryOrbit, 0xc5a5ff, 0.6);

    const primary = createStar(binaryGroup, {
        radius: 0.43,
        surface: "#f5b77c",
        hot: "#fff0d4",
        glowInner: "rgba(255,220,170,0.85)",
        glowOuter: "rgba(255,150,90,0.42)",
        glowColor: 0xffb477,
        lightColor: 0xffc58f,
        lightIntensity: 45,
        lightDistance: 28
    });

    primary.group.position.set(0, 0, 0);

    const secondary = createStar(binaryGroup, {
        radius: 0.29,
        surface: "#bd9bdc",
        hot: "#e8d7ff",
        glowInner: "rgba(220,190,255,0.85)",
        glowOuter: "rgba(130,90,200,0.4)",
        glowColor: 0xb79ae8,
        lightColor: 0xbda4ff,
        lightIntensity: 24,
        lightDistance: 20
    });

    binaryStars = [
        {
            star: secondary,
            orbitRadius: secondaryOrbit,
            phaseOffset: 0
        }
    ];

    createPlanet(activeGroup, {
        radius: 0.52,
        orbit: 5.4,
        speed: 0.14,
        angle: 1.2,
        kind: "gas",
        atmosphere: 0xb1a0bd,
        atmosphereOpacity: 0.17,
        orbitColor: 0x9a79a0
    });

    camera.position.set(0, 9, 19);
    controls.target.set(0, 0, 0);
    controls.update();
}

// SYSTEM SWITCHER

function loadSystem(system) {
    if (system === "wasp") buildWasp();
    if (system === "trappist") buildTrappist();
    if (system === "kepler") buildKepler();
}

document.getElementById("system-select").addEventListener("change", e => {
    loadSystem(e.target.value);
});

document.getElementById("pause-button").addEventListener("click", () => {
    paused = !paused;

    document.getElementById("pause-button").textContent =
        paused ? "RESUME" : "PAUSE";
});

// ANIMATION

function animate() {
    requestAnimationFrame(animate);

    const delta = Math.min(clock.getDelta(), 0.05);

    if (!paused) {
        elapsed += delta;

        animationItems.forEach(item => {
            if (item.type === "planet") {
                item.angle += item.speed * delta;

                item.orbitGroup.position.set(
                    item.orbit * Math.cos(item.angle),
                    item.tilt,
                    item.orbit * Math.sin(item.angle)
                );

                item.object.rotation.y += delta * 0.12;
            }

            if (item.type === "arc") {
                item.object.material.opacity =
                    0.42 + Math.sin(elapsed * 1.7 + item.phase) * 0.18;
            }
        });

        // Only the smaller companion star moves.
        // The primary remains fixed at the centre.

        binaryStars.forEach(entry => {
            const angle = elapsed * 0.55 + entry.phaseOffset;

            entry.star.group.position.set(
                entry.orbitRadius * Math.cos(angle),
                0,
                entry.orbitRadius * Math.sin(angle)
            );
        });
    }

    controls.update();
    renderer.render(scene, camera);
}

// RESIZE

window.addEventListener("resize", () => {
    const width = container.clientWidth;
    const height = container.clientHeight;

    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height);
});

// START

createStarField(scene);
loadSystem("wasp");
animate();

</script>
</body>
</html>
"""

components.html(html, height=740, scrolling=False)

st.caption(
    "Visual note: these are procedural 3D artistic representations. "
    "Planet sizes, orbital distances and orbital speeds are not to scale."
)
