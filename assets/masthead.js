// Cycle crops as visitors navigate, remaining still while they read.
(() => {
  const crops = ['reflection','reflection-upper','reflection-lower','reflection-gold'];
  let index = 0;
  try {
    const path = location.pathname;
    const prev = JSON.parse(sessionStorage.getItem('david-masthead') || 'null');
    if (prev && Number.isInteger(prev.index) && prev.index >= 0 && prev.index < crops.length) {
      index = prev.path === path ? prev.index : (prev.index + 1) % crops.length;
    }
    sessionStorage.setItem('david-masthead', JSON.stringify({path,index}));
  } catch (_) {
    index = Number(document.body.dataset.fallbackCrop || 0) % crops.length;
  }
  document.body.dataset.header = crops[index];
})();
