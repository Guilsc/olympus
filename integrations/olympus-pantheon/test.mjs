// node test.mjs <built plugin.js>  (no packages, browser or network)
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {performance} from 'node:perf_hooks'
import vm from 'node:vm'
const source = readFileSync(process.argv[2], 'utf8')
assert(!/\b(fetch|setTimeout|setInterval|localStorage|requestTheme|setTheme|XMLHttpRequest|WebSocket)\b/.test(source))
const records = []
const listeners = new Set()
const atom = {get:()=>profile, listen(fn){listeners.add(fn);return ()=>listeners.delete(fn)}}
let profile = 'default', tab = 'workspace', painted = '', observer, paints = 0, unmount
const strip = {isConnected:true,querySelector:()=>({getAttribute:()=>tab})}
const ctx = {
  host:{state:{focusedSessionProfile:atom}}, document:{querySelector:()=>strip},
  MutationObserver:class {
    constructor(fn){this.fn=fn}
    observe(node,options){assert.equal(node,strip);assert(options.attributeFilter.includes('aria-selected'));observer=this.fn}
    disconnect(){observer=null}
  },
  THEMES_AREA:'themes', TITLEBAR_AREAS:{right:'titleBar.right'}, queueMicrotask,
  useTheme:()=>({resolvedMode:'dark',previewTheme(n){assert(records.some(r=>r.data?.name===n));painted=n;paints++},
               clearThemePreview(){painted='';paints++}}),
  createElement:fn=>fn(),useEffect:fn=>{unmount=fn()}
}
vm.runInNewContext(source.replace(/^import .*$/gm,'').replace('export default {','globalThis.plugin = {'),ctx)
ctx.plugin.register({registerMany(rs){records.push(...rs)},register(r){r.render()}})
assert.equal(records.length,8)
assert.equal(paints,0)
async function focus(p,t='workspace'){
  profile=p;tab=t
  for(const notify of listeners)notify()
  observer()
  await Promise.resolve()
}
const roles = ['zeus','hermes','apollo','athena','hestia','hephaestus','prometheus','aphrodite']
for(const role of roles){
  await focus('olympus-'+role)
  assert.equal(painted,'olympus-session-'+role)
  const theme=records.find(r=>r.data.name===painted).data
  assert.match(theme.customCSS,/data:image\/png;base64,/)
  assert(!theme.customCSS.includes('undefined'))
  assert.equal(theme.colors,theme.darkColors)
}
const room='plugin-workspace:hermes-bots:group:canonical-local-default-olympus-specialists'
await focus('olympus-hermes',room)
assert.equal(painted,'olympus-session-zeus')
await focus('olympus-hermes',room+'-other')
assert.equal(painted,'')
await focus('olympus-apollo','settings')
assert.equal(painted,'')
await focus('olympus-zeus-other')
assert.equal(painted,'')
await focus('default')
assert.equal(painted,'')
await focus('olympus-athena')
const start=paints, t=performance.now()
for(let i=0;i<10000;i++) await focus('olympus-athena')
const elapsed=performance.now()-t
assert.equal(paints,start)
const a=performance.now()
for(let i=0;i<10000;i++) await focus('olympus-'+roles[i%8])
assert.equal(paints,start+10000)
console.log('Mock SDK, 10k switches (ms)',(performance.now()-a).toFixed(2),'10k repeated signals (ms)',elapsed.toFixed(2),'redundant paints',0)
observer()
unmount()
await Promise.resolve()
assert.equal(observer,null)
assert.equal(painted,'')
assert.equal(listeners.size,0)
console.log('PASS: 8 roles, room priority, unrelated tabs, Core, teardown and coalescing')
