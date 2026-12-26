const fs = require("node:fs");
const validator = require("../../_bang-chung/T-039/package/index.js");
(async () => {
  for (const name of ["trang","den"]) {
    const data = fs.readFileSync(__dirname + "/rong-" + name + ".glb");
    const {issues} = await validator.validateBytes(new Uint8Array(data));
    console.log(name,issues.numErrors,issues.numWarnings,issues.messages.filter(m => m.severity<2).slice(0,6));
    if (issues.numErrors || issues.numWarnings) process.exitCode = 1;
  }
})().catch(error => {console.error(error);process.exitCode=1;});
