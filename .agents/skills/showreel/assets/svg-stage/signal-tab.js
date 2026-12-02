/* Local classic script. Bind one inline instance per document; no timers or state integration. */
function bindSignalTab(svg) {
  const node = id => {
    const n = svg.querySelector('#tab-' + id);
    if (!n) throw Error('Missing signal-tab part: ' + id);
    return n;
  };
  const [back, shadow, mid, edge, ply, face, front] =
    ['back', 'shadow', 'mid', 'edge', 'ply', 'face', 'front'].map(node);
  const move = (n,x,y) => n.setAttribute('transform', `translate(${x} ${y})`);
  return function pose(progress) {
    const u = Math.max(0, Math.min(1, progress)), p = u*u*(3-2*u);
    move(back,-9*p,0); move(front,-118*p,0); move(mid,-28*p,0);
    // Right edge stays attached to face. The far edge is offset right and up.
    const x = 422-47*p, y = 90-18*p, dx = 31*p, dy = -8*p;
    face.setAttribute('transform', `matrix(${1-47*p/222} ${-18*p/222} 0 1 ${200*47*p/222} ${200*18*p/222})`);
    edge.setAttribute('d', `M${x} ${y}l${dx} ${dy}v170l${-dx} ${-dy}Z`);
    ply.setAttribute('d', `M${x+dx*.42} ${y+dy*.42+1}v168`);
    move(shadow,-42*p,-7*p); shadow.setAttribute('opacity', 1-.18*p);
  };
}
