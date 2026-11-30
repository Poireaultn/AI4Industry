// Utilitaire de remise uniquement : NODE_PATH doit contenir Playwright.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
(async () => {
  const root = path.resolve(__dirname, '..');
  const config = Object.fromEntries(fs.readFileSync(path.join(root,'.env'),'utf8').split(/\r?\n/).filter(l=>l && !l.startsWith('#') && l.includes('=')).map(l=>[l.slice(0,l.indexOf('=')),l.slice(l.indexOf('=')+1)]));
  const browser = await chromium.launch({ headless:true, channel:'chrome' });
  try {
    const page = await browser.newPage({ viewport: {width:1100,height:1000}, deviceScaleFactor:1 });
    for (const [label,port] of [['manual',config.MANUAL_WORDPRESS_PORT || '8082'], ['compose',config.WORDPRESS_PORT || '8083']]) {
      await page.goto(`http://127.0.0.1:${port}/wp-admin/install.php?step=1`,{waitUntil:'networkidle'});
      await page.locator('#weblog_title').waitFor();
      // Aucun formulaire n'est envoyé. Masquer la suggestion de mot de passe non utilisée.
      await page.locator('#pass1').evaluate(e => e.type = 'password');
      await page.screenshot({path:path.join(root,'reports',`wordpress-${label}.png`),fullPage:true});
      console.log(`${label}: formulaire WordPress visible`);
    }
    const token = encodeURIComponent(config.JUPYTER_TOKEN);
    await page.goto(`http://127.0.0.1:${config.JUPYTER_PORT || '8889'}/lab/tree/TP_AI4Industry.ipynb?token=${token}`,{waitUntil:'domcontentloaded'});
    await page.locator('.jp-Notebook').waitFor({timeout:60000});
    await page.locator('.jp-Notebook .jp-RenderedMarkdown h1').waitFor({timeout:60000});
    await page.locator('.jp-Notebook .jp-OutputArea-output').first().waitFor({timeout:60000});
    // Fermer la notification initiale si elle est présente.
    const dismiss = page.getByRole('button',{name:'Dismiss'});
    if (await dismiss.count()) await dismiss.first().click();
    const noNews = page.getByRole('button', {name:'No',exact:true});
    if (await noNews.count()) {
      await noNews.first().click();
      await noNews.first().waitFor({state:'hidden',timeout:15000});
    }
    const ignoreUpdates = page.getByRole('button', {name:'Ignore all updates',exact:true});
    if (await ignoreUpdates.count()) {
      await ignoreUpdates.click();
      await ignoreUpdates.waitFor({state:'hidden',timeout:15000});
    }
    await page.getByText('Python (AI4Industry) | Idle', {exact:false}).first().waitFor({timeout:45000});
    await page.locator('.jp-Notebook .jp-Cell').first().waitFor();
    await page.screenshot({path:path.join(root,'reports','jupyter-notebook.png'),fullPage:true});
    console.log('Jupyter: notebook visible');
  } finally { await browser.close(); }
})().catch(error => { console.error(error.message); process.exitCode=1; });
