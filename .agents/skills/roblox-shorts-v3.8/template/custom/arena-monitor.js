// Tactical non-overlapping HUD readouts for 60s Remake: scan999 | scan0 | error | infinity
export default {
  kind: 'screen',
  draw(ctx, { W, H, shotTe = 0, t = 0, mode = 'scan999' }) {
    const s = W / 1080
    const pop = shotTe < 0.16 ? 0.72 + (shotTe / 0.16) * 0.34 : Math.max(1, 1.06 - (shotTe - 0.16) * 0.5)

    if (mode === 'scan999') {
      ctx.save()
      ctx.translate(W - 470 * s, H * 0.225)
      ctx.scale(pop, pop)
      ctx.fillStyle = 'rgba(24, 10, 26, 0.90)'
      ctx.beginPath()
      ctx.roundRect(0, 0, 410 * s, 134 * s, 18 * s)
      ctx.fill()
      ctx.lineWidth = 4.5 * s
      ctx.strokeStyle = '#ff4d00'
      ctx.stroke()

      ctx.fillStyle = '#fbbf24'
      ctx.font = `800 ${Math.round(25 * s)}px Arial, sans-serif`
      ctx.fillText('VICTOR // RECORD HIGH', 24 * s, 44 * s)

      ctx.fillStyle = '#ff3b3b'
      ctx.font = `900 ${Math.round(54 * s)}px Arial, sans-serif`
      ctx.fillText('POWER: 999', 24 * s, 106 * s)
      ctx.restore()
      return
    }

    if (mode === 'scan0') {
      ctx.save()
      ctx.translate(60 * s, H * 0.225)
      ctx.scale(pop, pop)
      ctx.fillStyle = 'rgba(15, 23, 42, 0.90)'
      ctx.beginPath()
      ctx.roundRect(0, 0, 410 * s, 134 * s, 18 * s)
      ctx.fill()
      ctx.lineWidth = 4.5 * s
      ctx.strokeStyle = '#ff2e93'
      ctx.stroke()

      ctx.fillStyle = '#38bdf8'
      ctx.font = `800 ${Math.round(25 * s)}px Arial, sans-serif`
      ctx.fillText('ELI // SCAN RESULT', 24 * s, 44 * s)

      ctx.fillStyle = '#ff4d6d'
      ctx.font = `900 ${Math.round(54 * s)}px Arial, sans-serif`
      ctx.fillText('POWER: 0', 24 * s, 106 * s)
      ctx.restore()
      return
    }

    if (mode === 'error') {
      // Sleek cyber glitch horizontal scanbars + upper center ERROR warning panel (never hides center faces)
      ctx.save()
      const jitterX = Math.sin(t * 48) * 6 * s
      ctx.fillStyle = 'rgba(255, 46, 147, 0.08)'
      for (let y = 0; y < H; y += 28 * s) {
        if (((Math.floor(t * 24) + y) % 5) === 0) {
          ctx.fillRect(0, y, W, 6 * s)
        }
      }

      ctx.translate(W * 0.5 + jitterX, H * 0.225)
      ctx.beginPath()
      ctx.roundRect(-410 * s, 0, 820 * s, 152 * s, 20 * s)
      ctx.fillStyle = 'rgba(17, 12, 34, 0.94)'
      ctx.fill()
      ctx.lineWidth = 5 * s
      ctx.strokeStyle = Math.sin(t * 28) > 0 ? '#ff2e93' : '#fbbf24'
      ctx.stroke()

      ctx.textAlign = 'center'
      ctx.fillStyle = '#fbbf24'
      ctx.font = `900 ${Math.round(40 * s)}px Arial, sans-serif`
      ctx.fillText('SYSTEM ERROR // OVERLOAD', 0, 56 * s)

      ctx.fillStyle = '#ffffff'
      ctx.font = `800 ${Math.round(33 * s)}px Arial, sans-serif`
      ctx.fillText('POWER LEVEL CANNOT BE MEASURED', 0, 114 * s)
      ctx.restore()
      return
    }

    if (mode === 'infinity') {
      ctx.save()
      ctx.translate(W * 0.5, H * 0.14)
      ctx.scale(pop, pop)
      ctx.beginPath()
      ctx.roundRect(-410 * s, 0, 820 * s, 148 * s, 20 * s)
      ctx.fillStyle = 'rgba(12, 16, 38, 0.92)'
      ctx.fill()
      ctx.lineWidth = 5 * s
      ctx.strokeStyle = '#fbbf24'
      ctx.stroke()

      ctx.textAlign = 'center'
      ctx.fillStyle = '#38bdf8'
      ctx.font = `800 ${Math.round(28 * s)}px Arial, sans-serif`
      ctx.fillText('SECRET ARCHIVE // TRUE READING', 0, 48 * s)

      ctx.fillStyle = '#fde047'
      ctx.font = `900 ${Math.round(52 * s)}px Arial, sans-serif`
      ctx.fillText('POWER LEVEL: INFINITY ∞', 0, 114 * s)
      ctx.restore()
    }
  },
}

