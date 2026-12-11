// make_pdf.js
// -----------
// OPTIONAL: turns Case_Study_Report.html into Case_Study_Report.pdf.
// Needs Node.js + Playwright (npm install playwright && npx playwright install chromium).
// Easier alternative: open the HTML file in Chrome -> Print -> "Save as PDF".
//
// Run from the project folder:   node report/make_pdf.js

const path = require("path");
const { chromium } = require("playwright");

const htmlFile = path.join(__dirname, "Case_Study_Report.html");
const pdfFile = path.join(__dirname, "Case_Study_Report.pdf");

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto("file://" + htmlFile);
  await page.pdf({
    path: pdfFile,
    format: "A4",
    printBackground: true,
    displayHeaderFooter: true,
    headerTemplate: "<span></span>",
    footerTemplate:
      '<div style="font-size:8px;width:100%;padding:0 14mm;color:#8a909a;display:flex;justify-content:space-between;">' +
      "<span>Fauzan Baig &middot; 150096724092 &middot; Chunking Strategies Case Study</span>" +
      '<span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>',
    margin: { top: "16mm", bottom: "18mm", left: "14mm", right: "14mm" },
  });
  await browser.close();
  console.log("Saved " + pdfFile);
})();
