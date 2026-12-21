'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import type { Status } from '@/data/eras'

type MiniEra = { key: string; name: string; years: string; weight: number; status: Status; govFrom?: number }

export function PanoramaShell({ eras, children }: { eras: MiniEra[]; children: React.ReactNode }) {
  const trackRef = useRef<HTMLDivElement>(null)
  const [active, setActive] = useState(0)
  const [atStart, setAtStart] = useState(true)
  const [atEnd, setAtEnd] = useState(false)

  const columns = () => Array.from(trackRef.current?.querySelectorAll<HTMLElement>('.era') ?? [])
  const labelWidth = () => trackRef.current?.querySelector<HTMLElement>('.pano-labels')?.offsetWidth ?? 0

  // 미니맵·방향키로 고른 시대. 끝까지 스크롤해도 왼쪽에 올 수 없는 마지막 시대들을 위해 기억한다.
  const pendingRef = useRef<number | null>(null)

  const sync = useCallback(() => {
    const track = trackRef.current
    if (!track) return
    const cols = columns()
    const x = track.scrollLeft + labelWidth() + 48
    const end = track.scrollLeft + track.clientWidth >= track.scrollWidth - 4
    let idx = 0
    cols.forEach((c, i) => { if (c.offsetLeft <= x) idx = i })
    const pending = pendingRef.current
    if (pending !== null) {
      const target = cols[pending]
      if (end || (target && Math.abs(track.scrollLeft - (target.offsetLeft - labelWidth())) < 4)) idx = pending
    } else if (end) {
      idx = cols.length - 1
    }
    setActive(idx)
    setAtStart(track.scrollLeft < 4)
    setAtEnd(end)
  }, [])

  const goTo = useCallback((i: number) => {
    const track = trackRef.current
    const cols = columns()
    const next = Math.max(0, Math.min(cols.length - 1, i))
    const target = cols[next]
    if (!track || !target) return
    pendingRef.current = next
    setActive(next)
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    track.scrollTo({ left: target.offsetLeft - labelWidth(), behavior: reduce ? 'auto' : 'smooth' })
  }, [])

  useEffect(() => {
    const track = trackRef.current
    if (!track) return
    let frame = 0
    const onScroll = () => { cancelAnimationFrame(frame); frame = requestAnimationFrame(sync) }
    track.addEventListener('scroll', onScroll, { passive: true })
    window.addEventListener('resize', onScroll)
    sync()

    // 마우스 끌기로 가로 이동 (터치·펜은 기본 스크롤 유지)
    let dragging = false, startX = 0, startLeft = 0, moved = 0
    // 사용자가 직접 스크롤하기 시작하면 미니맵 선택을 잊는다
    const manual = () => { pendingRef.current = null }
    track.addEventListener('wheel', manual, { passive: true })
    track.addEventListener('touchstart', manual, { passive: true })

    const down = (e: PointerEvent) => {
      manual()
      if (e.pointerType !== 'mouse' || e.button !== 0) return
      if ((e.target as HTMLElement).closest('a, button')) return
      dragging = true; moved = 0; startX = e.clientX; startLeft = track.scrollLeft
      track.classList.add('dragging')
    }
    const move = (e: PointerEvent) => {
      if (!dragging) return
      const dx = e.clientX - startX
      moved = Math.max(moved, Math.abs(dx))
      if (moved > 3) track.setPointerCapture(e.pointerId)
      track.scrollLeft = startLeft - dx
    }
    const up = (e: PointerEvent) => {
      if (!dragging) return
      dragging = false
      track.classList.remove('dragging')
      if (track.hasPointerCapture(e.pointerId)) track.releasePointerCapture(e.pointerId)
    }
    track.addEventListener('pointerdown', down)
    track.addEventListener('pointermove', move)
    track.addEventListener('pointerup', up)
    track.addEventListener('pointercancel', up)
    return () => {
      cancelAnimationFrame(frame)
      track.removeEventListener('scroll', onScroll)
      window.removeEventListener('resize', onScroll)
      track.removeEventListener('wheel', manual)
      track.removeEventListener('touchstart', manual)
      track.removeEventListener('pointerdown', down)
      track.removeEventListener('pointermove', move)
      track.removeEventListener('pointerup', up)
      track.removeEventListener('pointercancel', up)
    }
  }, [sync])

  const onKey = (e: React.KeyboardEvent) => {
    const map: Record<string, number> = { ArrowRight: active + 1, ArrowLeft: active - 1, Home: 0, End: eras.length - 1 }
    if (e.key in map) { e.preventDefault(); goTo(map[e.key]) }
  }

  const current = eras[active]

  return (
    <div className="pano">
      <div className="pano-bar">
        <div className="wrap pano-bar-inner">
          <p className="pano-now" aria-live="polite">
            <span className="pano-now-key">{current.key}</span>
            <span className="pano-now-text">
              <b>{String(active + 1).padStart(2, '0')} {current.name}</b>
              <i>{current.years}</i>
            </span>
          </p>
          <ol className="minimap" aria-label="시대 바로가기">
            {eras.map((e, i) => (
              <li key={e.key} style={{ flexGrow: e.weight }}>
                <button
                  type="button"
                  className={`mm-seg mm-${e.status}${i === active ? ' on' : ''}`}
                  style={e.govFrom !== undefined ? ({ '--gov-from': `${e.govFrom * 100}%` } as React.CSSProperties) : undefined}
                  onClick={() => goTo(i)}
                  aria-label={`${i + 1}. ${e.name} (${e.years})`}
                  aria-current={i === active ? 'step' : undefined}
                >
                  <span className="mm-key">{e.key}</span>
                </button>
              </li>
            ))}
          </ol>
          <div className="pano-ctrl">
            <button type="button" onClick={() => goTo(active - 1)} disabled={atStart} aria-label="이전 시대">←</button>
            <button type="button" onClick={() => goTo(active + 1)} disabled={atEnd} aria-label="다음 시대">→</button>
          </div>
        </div>
        <div className="pano-progress" aria-hidden="true"><span /></div>
      </div>
      <div
        ref={trackRef}
        className="pano-track"
        tabIndex={0}
        role="region"
        aria-label="민주 파노라마 차트. 좌우 화살표 키로 시대를 이동합니다."
        onKeyDown={onKey}
      >
        {children}
      </div>
    </div>
  )
}
