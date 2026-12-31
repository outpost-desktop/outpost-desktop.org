// Run with Node.js and sharp installed. Original PNGs remain untouched.
const fs = require('fs');
const sharp = require('sharp');
const screenshots = ['applications','display-settings','focused-desktop','four-workspaces','global-settings','login-screen','overview','workspace-overview'];
const backgrounds = ['graphite-waves','teal-waves','hero-moss-glass'];
(async () => {
  let before = 0, after = 0;
  for (const name of [...screenshots, ...backgrounds]) {
    const source = `site/assets/${name}.png`;
    before += fs.statSync(source).size;
    for (const width of screenshots.includes(name) ? [800,1600] : [1600]) {
      const target = `site/assets/${name}-${width}.webp`;
      await sharp(source).resize({width,withoutEnlargement:true}).webp({quality:screenshots.includes(name)?86:80,effort:6}).toFile(target);
      if (width === 1600) after += fs.statSync(target).size;
    }
  }
  console.log(JSON.stringify({originalBytes:before,desktopWebpBytes:after,reductionPercent:Math.round((1-after/before)*100)}));
})();
