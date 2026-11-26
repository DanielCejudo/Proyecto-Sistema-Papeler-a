const { chromium } = require('C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules/playwright');
const fs = require('node:fs');
(async () => {
  const browser = await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  const page = await browser.newPage({viewport:{width:1366,height:900},deviceScaleFactor:1});
  const base='http://127.0.0.1:8765';
  const evidence=[];
  page.on('response', r=>{if(r.url().startsWith(base)&&r.request().resourceType()==='document') evidence.push({method:r.request().method(),path:new URL(r.url()).pathname,status:r.status()});});
  const shot=async name=>{
    const path=`tmp/pdfs/${name}.png`;
    if(name==='09_admin') {
      await page.locator('#container').screenshot({path});
    } else if(await page.locator('.card form').count()) {
      await page.locator('.card').screenshot({path});
    } else {
      const box=await page.locator('body > .container').boundingBox();
      await page.screenshot({path,clip:{x:Math.max(0,box.x-8),y:0,width:box.width+16,height:Math.ceil(box.y+box.height+18)}});
    }
  };
  await page.goto(base+'/inventario/',{waitUntil:'networkidle'});
  await shot('01_inventario');
  console.log('Bootstrap',await page.locator('nav').evaluate(el=>getComputedStyle(el).backgroundColor));
  await page.getByRole('link',{name:'+ Nuevo Producto'}).click();
  await page.locator('#id_codigo_barras').fill('REPORTE-001');
  await page.locator('#id_nombre').fill('Cuaderno de demostración');
  const category=await page.locator('#id_categoria option').nth(1).getAttribute('value');
  await page.locator('#id_categoria').selectOption(category);
  await page.locator('#id_precio_compra').fill('20.00');
  await page.locator('#id_precio_venta').fill('35.00');
  await page.locator('#id_stock').fill('12');
  await shot('02_alta');
  await page.locator('button[type=submit]').click();
  await page.waitForURL('**/inventario/');
  let row=page.getByRole('row').filter({hasText:'Cuaderno de demostración'});
  const edit=await row.getByRole('link',{name:'Editar'}).getAttribute('href');
  const id=edit.match(/editar\/(\d+)/)[1];
  await row.getByRole('link',{name:'Editar'}).click();
  await page.locator('#id_precio_venta').fill('40.00');
  await shot('03_edicion');
  await page.locator('button[type=submit]').click();
  await page.waitForURL('**/inventario/');
  await page.getByRole('link',{name:'Vender'}).click();
  await page.locator('#id_producto').selectOption(id);
  await page.locator('#id_cantidad').fill('3');
  await shot('04_venta');
  await page.locator('button[type=submit]').click();
  await page.waitForURL('**/inventario/');
  await shot('05_stock');
  await page.getByRole('link',{name:'Historial',exact:false}).click();
  await shot('06_historial');
  await page.goto(base+'/ventas/registrar/');
  await page.locator('#id_producto').selectOption(id);
  await page.locator('#id_cantidad').fill('999');
  await page.locator('button[type=submit]').click();
  await page.getByText('Error: Solo tienes 9 en stock.').waitFor();
  await shot('07_error');
  await page.goto(base+`/inventario/eliminar/${id}/`);
  await shot('08_eliminar');
  await page.locator('button[type=submit]').click();
  await page.waitForURL('**/inventario/');
  if(await page.getByRole('row').filter({hasText:'Cuaderno de demostración'}).count()) throw Error('El producto sigue visible');
  await page.goto(base+'/admin/login/',{waitUntil:'networkidle'});
  await shot('09_admin');
  fs.writeFileSync('tmp/pdfs/http_evidence.json', JSON.stringify(evidence,null,2));
  console.log('Capturas completas',evidence);
  await browser.close();
})().catch(e=>{console.error(e); process.exit(1);});
