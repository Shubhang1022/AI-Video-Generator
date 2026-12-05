// Radiant awakened golden energy core & infinity rune halo on Eli's palm in Scenes 5 & 6 ("awakened seal").
export default {
  kind: 'thing',
  build({ T }) {
    const g = new T.Group()
    const parts = { sparks: [] }

    const core = new T.Mesh(
      new T.OctahedronGeometry(0.28, 1),
      new T.MeshStandardMaterial({
        color: '#fffbeb',
        emissive: '#fbbf24',
        emissiveIntensity: 3.6,
        roughness: 0.12,
      })
    )
    g.add(core)
    parts.core = core

    const halo1 = new T.Mesh(
      new T.TorusGeometry(0.48, 0.045, 10, 36),
      new T.MeshStandardMaterial({ color: '#fde68a', emissive: '#f59e0b', emissiveIntensity: 3.0 })
    )
    const halo2 = new T.Mesh(
      new T.TorusGeometry(0.64, 0.032, 8, 36),
      new T.MeshStandardMaterial({ color: '#fef08a', emissive: '#ffaa00', emissiveIntensity: 2.5 })
    )
    g.add(halo1, halo2)
    parts.halo1 = halo1
    parts.halo2 = halo2

    for (let i = 0; i < 6; i++) {
      const m = new T.Mesh(
        new T.OctahedronGeometry(0.08, 0),
        new T.MeshStandardMaterial({ color: '#fff3b0', emissive: '#ffb703', emissiveIntensity: 3.2 })
      )
      m.userData.ang = (i / 6) * Math.PI * 2
      g.add(m)
      parts.sparks.push(m)
    }

    const light = new T.PointLight('#fbbf24', 5.2, 16)
    light.position.set(0, 0.35, 0.4)
    g.add(light)
    parts.light = light

    g.userData.parts = parts
    return g
  },
  update(root, { t = 0 }) {
    const g = root.userData.g ?? root
    const p = g.userData.parts ?? root.userData.parts
    if (!p) return
    p.core.rotation.y = t * 4.0
    p.core.rotation.z = t * 2.1
    p.halo1.rotation.z = t * 3.2
    p.halo1.rotation.x = Math.sin(t * 2.5) * 0.4
    p.halo2.rotation.y = -t * 2.6
    p.halo2.rotation.z = Math.cos(t * 2.2) * 0.5
    p.sparks.forEach((m, i) => {
      const a = m.userData.ang + t * 3.8
      const r = 0.62 + Math.sin(t * 6 + i) * 0.1
      m.position.set(Math.cos(a) * r, Math.sin(a) * r * 0.5, Math.sin(a + 1.2) * 0.3)
      m.rotation.y = t * 5 + i
    })
    p.light.intensity = 4.8 + Math.sin(t * 11) * 1.1
  },
}

