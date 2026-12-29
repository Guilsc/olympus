// The builder injects eight local palettes. No networking, saved preferences or gateway hooks.
import { host, THEMES_AREA, TITLEBAR_AREAS, useTheme } from '@hermes/plugin-sdk'
import { createElement, useEffect } from 'react'

const palettes = /*PALETTES*/{}
const mainStrip = '[data-zone-tabstrip="grp-main"]'
const selected = '[data-tree-tab][aria-selected="true"]'
const planningRoom = /^plugin-workspace:hermes-bots:group:canonical-[a-z0-9_-]+-default-olympus-specialists$/i
const roleName = role => 'olympus-session-' + role

function target(tab, profile) {
  if (planningRoom.test(tab)) return roleName('zeus')
  if (tab && tab !== 'workspace') return null
  const role = /^olympus-([a-z]+)$/.exec(profile)?.[1]
  return role && Object.hasOwn(palettes, role) ? roleName(role) : null
}

function makeTheme(role, {colors, terminal, hero, vars}) {
  const name = roleName(role)
  const label = 'Olympus · ' + role[0].toUpperCase() + role.slice(1)
  const flame = role === 'prometheus'
  // Prometheus carries the Helios fire with the blue of his Olympus emblem.
  const edge = flame ? '#69dffa' : vars.rule
  const paint = flame ? {...colors, composerRing:edge, ring:edge, midground:edge} : colors
  const root = ':root[data-hermes-theme^="' + name + '"]'
  const rail = root + ' [data-tree-group="grp-sessions"]'
  const customCSS = `
${root}:root:root {
 --portal-composer-fill:${vars.surface};
 --portal-composer-cta-fill:${vars.send};
 --portal-composer-cta-ink:${vars.sendInk};
}
${root} [data-zone-tabstrip="grp-main"] [data-tree-tab][data-active="true"] {
 box-shadow:inset 0 -2px ${edge};
}
@media (min-width: 720px) and (min-height: 510px) {
 ${rail} {position:relative; padding-top:clamp(64px, 12vh, 125px);}
 ${rail}::before {
  content:""; position:absolute; inset:0 0 auto; pointer-events:none;
  height:clamp(64px, 12vh, 125px); background:url("${hero}") center top / contain no-repeat;
  border-bottom:1px solid color-mix(in srgb, ${edge} 34%, transparent);
 }
}
`
  return {name,label,description:'Session palette for ' + label,colors:paint,darkColors:paint,
          terminal,darkTerminal:terminal,customCSS}
}

// Observe the main tab strip alone. Changes to streams, messages, tokens and sidebars
// are deliberately outside this observer. The SDK supplies the focused tile's profile.
function attach(state, preview, clear, mode, doc, Observer) {
  const profile = state.focusedSessionProfile || state.profile
  if (!profile?.get || !profile.listen || !preview || !clear) return
  let strip, current = null, disposed = false, queued = false
  const observer = new Observer(schedule)
  function sync() {
    queued = false
    if (disposed) return
    if (!strip?.isConnected) {
      observer.disconnect()
      strip = doc.querySelector(mainStrip)
      if (strip) observer.observe(strip, {childList:true, subtree:true, attributes:true,
        attributeFilter:['aria-selected','data-tree-tab']})
    }
    const tab = strip?.querySelector(selected)?.getAttribute('data-tree-tab') || ''
    const next = target(tab, profile.get())
    if (next === current) return
    if (next) preview(next, mode)
    else if (current) clear()
    current = next
  }
  function schedule() {
    if (!disposed && !queued) {
      queued = true
      queueMicrotask(sync)
    }
  }
  const off = [profile, state.focusedStoredSessionId, state.viewport]
    .filter(atom => atom?.listen).map(atom => atom.listen(schedule))
  sync()
  return () => {
    disposed = true
    observer.disconnect()
    for (const release of off) release()
    if (current) clear()
  }
}

function SessionPaint() {
  const {previewTheme, clearThemePreview, resolvedMode} = useTheme()
  useEffect(() => attach(host.state, previewTheme, clearThemePreview, resolvedMode,
    document, MutationObserver), [previewTheme, clearThemePreview, resolvedMode])
  return null
}

export default {
  id: 'olympus-session-themes',
  name: 'Olympus Session Themes',
  description: 'Temporary Pantheon colours and art for Olympus profiles and the Planning Room.',
  register(ctx) {
    ctx.registerMany(Object.entries(palettes).map(([id,entry]) =>
      ({id,area:THEMES_AREA,data:makeTheme(id,entry)})))
    ctx.register({id:'follow-focus',area:TITLEBAR_AREAS.right,render:() => createElement(SessionPaint)})
  }
}
