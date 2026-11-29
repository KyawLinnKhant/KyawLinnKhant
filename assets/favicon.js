/* Tab icon: the waving dog from assets/dog.gif.
   Firefox animates a GIF icon by itself. Chrome and Edge show only the first frame,
   so where ImageDecoder exists the frames are drawn into the icon one by one.
   Safari keeps a still dog. If dog.gif is missing, favicon.svg stays. */
(async () => {
  const SRC = 'assets/dog.gif';
  const SPEED = 2; /* play the tab icon twice as fast as the GIF */
  const link = document.querySelector('link[rel="icon"]');
  if (!link) return;
  let res;
  try { res = await fetch(SRC); } catch (e) { return; }
  if (!res.ok) return;
  link.type = 'image/gif';
  link.href = SRC;
  if (!('ImageDecoder' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  try {
    const dec = new ImageDecoder({ data: res.body, type: 'image/gif' });
    await dec.completed;
    const n = dec.tracks.selectedTrack.frameCount;
    if (n < 2) return;
    const c = document.createElement('canvas');
    c.width = c.height = 64;
    const g = c.getContext('2d');
    let i = 0;
    const step = async () => {
      if (document.hidden) { setTimeout(step, 1000); return; }
      const { image } = await dec.decode({ frameIndex: i });
      const w = image.displayWidth, h = image.displayHeight, s = Math.min(w, h) * 0.71; /* dog spans about 70% of the height */
      g.clearRect(0, 0, 64, 64);
      g.drawImage(image, (w - s) / 2, h - s, s, s, 0, 0, 64, 64); /* tight square on the dog, bottom centre */
      const ms = image.duration ? image.duration / 1000 : 100;
      image.close();
      link.type = 'image/png';
      link.href = c.toDataURL('image/png');
      i = (i + 1) % n;
      setTimeout(step, Math.max(ms / SPEED, 30));
    };
    step();
  } catch (e) { /* keep the plain GIF icon */ }
})();
