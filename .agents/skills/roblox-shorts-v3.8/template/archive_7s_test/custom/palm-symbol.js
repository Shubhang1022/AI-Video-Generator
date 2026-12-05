// Faint golden ancient symbol hovering above Eli's palm in Beat 3.
export default {
  kind: 'thing',
  build({ T }) {
    const g = new T.Group()
    const parts = {}

    const goldMat = new T.MeshStandardMaterial({
      color: '#ffd54a',
      emissive: '#ffae00',
      emissiveIntensity: 2.4,
      roughness: 0.2,
      metalness: 0.3,
      transparent: true,
      opacity: 0.9,
      side: T.DoubleSide,
    })

    const outerRing = new T.Mesh(new T.RingGeometry(0.32, 0.42, 32), goldMat)
    outerRing.rotation.x = -Math.PI / 2
    g.add(outerRing)
    parts.outerRing = outerRing

    const runeDiamond = new T.Mesh(new T.RingGeometry(0.14, 0.24, 4), goldMat.clone())
    runeDiamond.rotation.x = -Math.PI / 2
    runeDiamond.position.y = 0.04
    g.add(runeDiamond)
    parts.runeDiamond = runeDiamond

    const core = new T.Mesh(
      new T.OctahedronGeometry(0.14, 0),
      new T.MeshStandardMaterial({
        color: '#fff6c2',
        emissive: '#ffd21f',
        emissiveIntensity: 3.0,
        roughness: 0.15,
      })
    )
    core.position.y = 0.14
    g.add(core)
    parts.core = core

    const glowLight = new T.PointLight('#ffcc33', 2.8, 6.5)
    glowLight.position.set(0, 0.35, 0)
    g.add(glowLight)
    parts.glowLight = glowLight

    g.userData.parts = parts
    return g
  },
  update(root, { shotTe = 0 }) {
    const g = root.userData.g ?? root
    const p = g.userData.parts ?? root.userData.parts
    if (!p) return
    const ramp = Math.min(1, Math.max(0.2, shotTe / 0.55))
    const pulse = 0.85 + Math.sin(shotTe * 10) * 0.15
    p.outerRing.rotation.z = shotTe * 1.8
    p.runeDiamond.rotation.z = -shotTe * 2.6
    p.core.rotation.y = shotTe * 3.2
    p.core.position.y = 0.14 + Math.sin(shotTe * 5) * 0.04
    p.outerRing.material.opacity = 0.92 * ramp
    p.runeDiamond.material.opacity = 0.9 * ramp
    p.glowLight.intensity = 3.2 * ramp * pulse
    g.scale.setScalar(0.75 + 0.35 * ramp)
  },
}

