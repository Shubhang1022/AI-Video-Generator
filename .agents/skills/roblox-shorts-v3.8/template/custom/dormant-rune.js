// Mysterious faint ancient golden rune hovering softly above Eli's palm in Scene 4 ("dormant rune").
export default {
  kind: 'thing',
  build({ T }) {
    const g = new T.Group()
    const parts = {}

    const mat = new T.MeshStandardMaterial({
      color: '#ffd54a',
      emissive: '#ffaa00',
      emissiveIntensity: 2.5,
      transparent: true,
      opacity: 0.88,
      side: T.DoubleSide,
    })
    const outer = new T.Mesh(new T.RingGeometry(0.32, 0.42, 32), mat)
    outer.rotation.x = -Math.PI / 2
    const diamond = new T.Mesh(new T.RingGeometry(0.14, 0.24, 4), mat.clone())
    diamond.rotation.x = -Math.PI / 2
    diamond.position.y = 0.04
    const core = new T.Mesh(
      new T.OctahedronGeometry(0.14, 0),
      new T.MeshStandardMaterial({ color: '#fff6c2', emissive: '#ffd21f', emissiveIntensity: 3.0 })
    )
    core.position.y = 0.14

    const light = new T.PointLight('#ffcc33', 2.6, 6.5)
    light.position.y = 0.28
    g.add(outer, diamond, core, light)
    Object.assign(parts, { outer, diamond, core, light })
    g.userData.parts = parts
    return g
  },
  update(root, { shotTe = 0, t = 0 }) {
    const g = root.userData.g ?? root
    const p = g.userData.parts ?? root.userData.parts
    if (!p) return
    const ramp = Math.min(1, Math.max(0.3, shotTe / 0.45))
    p.outer.rotation.z = t * 1.9
    p.diamond.rotation.z = -t * 2.8
    p.core.rotation.y = t * 3.5
    p.core.position.y = 0.14 + Math.sin(t * 5) * 0.04
    p.outer.material.opacity = 0.88 * ramp
    p.diamond.material.opacity = 0.86 * ramp
    p.light.intensity = 2.6 * ramp * (0.85 + Math.sin(t * 10) * 0.15)
  },
}

