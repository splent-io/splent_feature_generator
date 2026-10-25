// What the SPLENT preset does not set for this feature: Pyodide's runtime,
// from npm, copied into assets/dist/pyodide/ as it is, where the generator
// bundle imports it at run time (assets/js/scripts.js), and the wrapper the
// runtime runs, fmgen_wrapper.py, a file of frontend/ beside it. Pyodide is
// MPL-2.0 and ships unmodified: it is not minified again (minimized), and
// the files served are the package's, byte for byte. The wheels it installs
// go to the same folder, from splent.vendored, which the preset copies.
const CopyPlugin = require("copy-webpack-plugin");

// The runtime: the module loadPyodide comes from, the interpreter and its
// standard library, and the lock that names the packages it loads itself
// (micropip and packaging, whose wheels splent.vendored brings).
const RUNTIME = [
  "pyodide.mjs",
  "pyodide.asm.js",
  "pyodide.asm.wasm",
  "python_stdlib.zip",
  "pyodide-lock.json",
];

module.exports = {
  // The LLM worker (assets/js/llm-worker.js) is a module worker, which
  // cannot load another chunk with importScripts: WebLLM stays in its one
  // chunk instead of a vendors chunk of its own.
  optimization: { splitChunks: false },
  plugins: [
    new CopyPlugin({
      patterns: [
        ...RUNTIME.map((file) => ({
          from: `node_modules/pyodide/${file}`,
          to: "pyodide/",
          info: { minimized: true },
        })),
        { from: "pyodide/fmgen_wrapper.py", to: "pyodide/" },
      ],
    }),
  ],
};
